// SPDX-License-Identifier: Apache-2.0
// Modified by Codex for Ibrahim Salama, 2026-12-07: browser-free router test entrypoint.
import {createRequire} from 'node:module';
import {fileURLToPath,pathToFileURL} from 'node:url';
import path from 'node:path';
const here=path.dirname(fileURLToPath(import.meta.url)),args=process.argv.slice(2);
const value=(key)=>{const i=args.indexOf(key);if(i<0||!args[i+1])throw new Error(`required ${key}`);return path.resolve(args[i+1]);};
const req=createRequire(import.meta.url),es=req(path.join(value('--node-modules'),'esbuild')),out=value('--out');
await es.build({entryPoints:[path.join(here,'test_arrow_router.ts')],bundle:true,platform:'node',format:'esm',outfile:out});
await import(pathToFileURL(out).href);
