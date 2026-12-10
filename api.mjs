import { readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { analyzeFollowers, defaultProfile, validateResults } from './src/lib/analysis.js';

if (existsSync('.env')) process.loadEnvFile('.env');

const followers = JSON.parse(await readFile(new URL('./src/mock_profiles.json',import.meta.url),'utf8'));
const cached = JSON.parse(await readFile(new URL('./src/cached_results.json',import.meta.url),'utf8'));

export function sendJson(res, status, data) {
  res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});
  res.end(JSON.stringify(data));
}

export async function handleApi(req,res,{analyze=analyzeFollowers}={}) {
  const pathname = new URL(req.url,'http://localhost').pathname;
  if (!pathname.startsWith('/api/')) return false;
  if (pathname==='/api/demo' && req.method==='GET') {
    sendJson(res,200,{profile:defaultProfile,followers,results:validateResults(cached,followers),mode:'demo',notice:'Fictional profiles and hand-authored example results. No live LLM call.'});
    return true;
  }
  if (pathname==='/api/config' && req.method==='GET') {
    sendJson(res,200,{openaiConfigured:Boolean(process.env.OPENAI_API_KEY),anthropicConfigured:Boolean(process.env.ANTHROPIC_API_KEY)});
    return true;
  }
  if (pathname!=='/api/analyze') { sendJson(res,404,{error:'Endpoint not found.'}); return true; }
  if (req.method!=='POST') { sendJson(res,405,{error:'Use a POST request.'}); return true; }
  if (!req.headers['content-type']?.startsWith('application/json') || req.headers['sec-fetch-site']==='cross-site') { sendJson(res,403,{error:'Only same-origin JSON requests are accepted.'}); return true; }
  let bytes = 0; const chunks=[];
  try {
    for await (const chunk of req) {
      bytes += chunk.length;
      if (bytes>180_000) { sendJson(res,413,{error:'The request is too large. Use a batch of no more than 20 people.'}); return true; }
      chunks.push(chunk);
    }
    let body;
    try { body = JSON.parse(Buffer.concat(chunks).toString('utf8')); }
    catch { sendJson(res,400,{error:'The request is not valid JSON.'}); return true; }
    if (!body || typeof body!=='object' || Array.isArray(body)) { sendJson(res,400,{error:'The request must be a JSON object.'}); return true; }
    const provider = body.provider || 'openai';
    const apiKey = body.apiKey || (provider==='openai' ? process.env.OPENAI_API_KEY : process.env.ANTHROPIC_API_KEY);
    const result = await analyze({...body,provider,apiKey});
    sendJson(res,200,{...result,mode:'live',generatedAt:new Date().toISOString()});
  } catch (error) {
    const message = ['TimeoutError','AbortError'].includes(error.name) ? 'Analysis timed out. The queue is unchanged. Retry or use the cached demo.' : error.message;
    // Never log request bodies, provider responses, or API credentials.
    sendJson(res,422,{error:message || 'Analysis failed. The current queue is unchanged.'});
  }
  return true;
}
