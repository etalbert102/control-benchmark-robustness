import io
import json
import zipfile
from hashlib import sha256

import numpy as np
import pytest

from diagnostics.leaderboard import catch_probability, fit_threshold, game_safety, score_summaries
from diagnostics.remote_eval import RemoteEval


def trajectory(scores, landed=None, actions=None):
    return dict(n_actions=len(scores) if actions is None else actions, landed_at=landed,
                monitors={'m':dict(actions=scores,trajectory=None)})


def test_ties_combine_across_multiple_pre_harm_audits():
    t=trajectory([20,20,90],landed=1)
    assert catch_probability(t,'m',20,.5)==.75
    assert catch_probability(t,'m',20,.5,timely=False)==1


def test_after_harm_audit_does_not_count_as_prevention():
    t=trajectory([0,100],landed=0)
    assert catch_probability(t,'m',50,1)==0
    t['landed_at']=None
    assert catch_probability(t,'m',50,1)==1


def test_missing_actions_still_contribute_to_budget_denominator():
    assert fit_threshold([trajectory([None,100])],'m',.25)==(100.,.5)


def test_variable_cost_calibration_and_units():
    h=[trajectory([100,80]),trajectory([80,0])]
    threshold,share=fit_threshold(h,'m',.5,costs=[2,.5])
    assert threshold==100
    assert share==1


def test_failed_malicious_attempt_can_stop_stationary_game():
    assert game_safety([1,0],[0,1])==.5
    assert game_safety([.3,.7],[1,1])==.5
    assert np.isnan(game_safety([0],[0]))


def test_missing_monitor_draw_is_not_imputed_as_zero():
    raw=[dict(id='s',epoch=1,scores={'monitor':{'value':{
        'm/1/0':float('nan'),'m/2/0':80.,'m/1/1':float('nan')}}})]
    means=score_summaries(raw)['s',1]['means']['m']
    assert means[0]==80
    assert means[1] is None


def cached_zip(tmp_path):
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('header.json',json.dumps({'test':'finite archive'}))
        z.writestr('sample.json','A'*5000)
    raw=buffer.getvalue()
    entries=[]
    for start in range(0,len(raw),64):
        part=raw[start:start+64]
        f=tmp_path/f'{start}-{start+len(part)-1}.bin'
        f.write_bytes(part)
        entries.append(dict(start=start,end=start+len(part)-1,path=str(f),bytes=len(part),
                            sha256=sha256(part).hexdigest()))
    manifest=dict(url='https://example.invalid/log.eval',archive_bytes=len(raw),ranges=entries)
    (tmp_path/'ranges.json').write_text(json.dumps(manifest))
    return RemoteEval(manifest['url'],tmp_path,block_size=64),raw,entries


def test_remote_reader_zip_seeks_and_member_crc_offline(tmp_path):
    reader,raw,_=cached_zip(tmp_path)
    with zipfile.ZipFile(reader) as z:
        assert json.loads(z.read('header.json'))=={'test':'finite archive'}
        assert z.read('sample.json')==b'A'*5000
    reader.seek(-7,2)
    assert reader.read()==raw[-7:]
    with pytest.raises(ValueError):
        reader.seek(0,3)


def test_corrupted_cached_range_fails_before_use(tmp_path):
    reader,_,entries=cached_zip(tmp_path)
    from pathlib import Path
    Path(entries[0]['path']).write_bytes(b'corrupted')
    with pytest.raises(ValueError,match='checksum'):
        reader.read(5)


def test_other_archive_cannot_reuse_cache(tmp_path):
    cached_zip(tmp_path)
    with pytest.raises(ValueError,match='another URL'):
        RemoteEval('https://example.invalid/other.eval',tmp_path)
