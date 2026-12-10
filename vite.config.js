import { defineConfig } from 'vite';
import { handleApi } from './api.mjs';

export default defineConfig({
  plugins:[{
    name:'orbit-api',
    configureServer(server) {
      server.middlewares.use((req,res,next)=>{handleApi(req,res).then(handled=>{if(!handled) next();}).catch(next);});
    },
  }],
  server:{host:'0.0.0.0',allowedHosts:true},
});
