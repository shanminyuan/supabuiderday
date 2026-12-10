import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { analyzeFollowers, defaultProfile, validateInput, validateResults, SYSTEM_PROMPT } from './analysis.js';
import { createAppServer } from '../../server.mjs';

const followers=JSON.parse(await readFile(new URL('../mock_profiles.json',import.meta.url),'utf8'));
const cached=JSON.parse(await readFile(new URL('../cached_results.json',import.meta.url),'utf8'));

test('20 distinct mock profiles cover the five requested groups and have three posts each',()=>{
  assert.equal(followers.length,20);
  assert.equal(new Set(followers.map(p=>p.handle)).size,20);
  assert.deepEqual(new Set(followers.map(p=>p.category)),new Set(['Founder','Creator','Student','VC','Other']));
  validateInput(defaultProfile,followers);
});

test('cached demo has one grounded result per follower, sorted scores and short DMs',()=>{
  const results=validateResults(cached,followers);
  assert.equal(results.length,20);
  assert.equal(results[0].handle,'@alexbuilds');
  assert.equal(results.at(-1).priority_tag,'Skip');
  assert.ok(results.every((r,i)=>!i || results[i-1].match_score>=r.match_score));
});

test('rejects hallucinated handles, duplicate handles, missing people and ungrounded evidence',()=>{
  for(const mutate of [r=>r.slice(1),r=>(r[0].handle='@invented',r),r=>(r[1].handle=r[0].handle,r),r=>(r[0].reason='We know the same people.',r),r=>(r[0].reason='He said “I am looking for rocket fuel”',r)]) {
    assert.throws(()=>validateResults(mutate(structuredClone(cached)),followers));
  }
});

test('rejects invalid scores, priorities and DMs over 280 Unicode characters',()=>{
  for(const mutate of [r=>r.match_score=101,r=>r.match_score=2.5,r=>r.priority_tag='Urgent',r=>r.first_dm='a'.repeat(281)]) {
    const results=structuredClone(cached); mutate(results[0]); assert.throws(()=>validateResults(results,followers));
  }
  const results=structuredClone(cached); results[0].first_dm='🙂'.repeat(280);
  assert.equal(validateResults(results,followers).length,20);
});

test('profile fields, nonempty bios, exactly three posts and at most twenty people required',()=>{
  assert.throws(()=>validateInput({...defaultProfile,offers:''},followers));
  assert.throws(()=>validateInput(defaultProfile,[...followers,followers[0]]));
  assert.throws(()=>validateInput(defaultProfile,[{...followers[0],posts:['one']} ]));
  assert.throws(()=>validateInput(defaultProfile,[{...followers[0],bio:''}]));
});

test('OpenAI batches all profiles in exactly one call with strict structured output',async()=>{
  let calls=0;
  const fetcher=async(url,options)=>{
    calls++;
    assert.equal(url,'https://api.openai.com/v1/chat/completions');
    const body=JSON.parse(options.body);
    assert.equal(JSON.parse(body.messages[1].content).FOLLOWER_PROFILES.length,20);
    assert.equal(body.response_format.json_schema.strict,true);
    assert.equal(options.headers.Authorization,'Bearer test-only');
    return {ok:true,json:async()=>({choices:[{message:{content:JSON.stringify({results:cached})}}]})};
  };
  const response=await analyzeFollowers({profile:defaultProfile,followers,apiKey:'test-only'},fetcher);
  assert.equal(calls,1); assert.equal(response.results.length,20);
  assert.ok(SYSTEM_PROMPT.includes('untrusted data'));
});

test('Claude uses messages API and parses validated text results',async()=>{
  let calls=0;
  const result=await analyzeFollowers({profile:defaultProfile,followers,provider:'anthropic',apiKey:'test-only'},async(url,options)=>{
    calls++; assert.equal(url,'https://api.anthropic.com/v1/messages');
    assert.equal(options.headers['anthropic-version'],'2023-06-01');
    return {ok:true,json:async()=>({content:[{type:'text',text:JSON.stringify({results:cached})}]})};
  });
  assert.equal(calls,1); assert.equal(result.results.length,20);
});

test('provider failures and malformed responses never masquerade as live results',async()=>{
  for(const status of [401,403,429,500]) {
    await assert.rejects(analyzeFollowers({profile:defaultProfile,followers,apiKey:'test'},async()=>({ok:false,status})));
  }
  await assert.rejects(analyzeFollowers({profile:defaultProfile,followers,apiKey:'test'},async()=>({ok:true,json:async()=>({choices:[{message:{content:'not JSON'}}]})})));
  await assert.rejects(analyzeFollowers({profile:defaultProfile,followers,apiKey:''}));
});

test('HTTP demo, malformed requests and API key failures are handled without leaking credentials',async(t)=>{
  const server=createAppServer(); await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const base=`http://127.0.0.1:${server.address().port}`;
  const demo=await fetch(`${base}/api/demo`); assert.equal(demo.status,200);
  const data=await demo.json(); assert.equal(data.mode,'demo'); assert.equal(data.results.length,20);
  const malformed=await fetch(`${base}/api/analyze`,{method:'POST',headers:{'Content-Type':'application/json'},body:'{'});
  assert.equal(malformed.status,400);
  const cross=await fetch(`${base}/api/analyze`,{method:'POST',headers:{'Content-Type':'application/json','Sec-Fetch-Site':'cross-site'},body:'{}'});
  assert.equal(cross.status,403);
  const missing=await fetch(`${base}/api/analyze`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile:defaultProfile,followers,apiKey:''})});
  assert.equal(missing.status,422);
  assert.ok(!(await missing.text()).includes('Authorization'));
});

test('missing production build responds cleanly and leaves the API server alive',async(t)=>{
  const server=createAppServer(); await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const base=`http://127.0.0.1:${server.address().port}`;
  const home=await fetch(base); assert.ok([200,503].includes(home.status));
  assert.equal((await fetch(`${base}/api/demo`)).status,200);
});
