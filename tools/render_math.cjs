const fs=require('fs'),path=require('path');
const katex=require(path.resolve(__dirname,'../assets/vendor/katex/katex.min.js'));
const entries=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(entries.map(e=>katex.renderToString(e.tex,{displayMode:e.display,output:'htmlAndMathml',throwOnError:true,strict:'error',trust:false}))));
