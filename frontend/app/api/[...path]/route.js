export const runtime = 'nodejs';
async function proxy(req,{params}) {
  try {
    const {path}=await params;
    if(Number(req.headers.get('content-length'))>26000000) return Response.json({detail:'Upload too large'},{status:413});
    const headers={}; let body;
    if(req.method==='POST') {
      const type=req.headers.get('content-type')||'';
      if(type.includes('multipart/form-data')) {
        const incoming=await req.formData();
        body=new FormData();
        for(const [key,value] of incoming.entries()) {
          if(typeof value==='string') body.append(key,value);
          else body.append(key,new Blob([await value.arrayBuffer()],{type:value.type}),value.name);
        }
      } else {body=await req.arrayBuffer(); if(type) headers['content-type']=type;}
    }
    const r=await fetch('http://127.0.0.1:8000/'+path.map(encodeURIComponent).join('/'),{method:req.method,headers,body,cache:'no-store'});
    return new Response(r.body,{status:r.status,headers:{'content-type':r.headers.get('content-type')||'application/json'}});
  } catch(e) {return Response.json({detail:'Upload or backend connection failed: '+e.message},{status:503});}
}
export const GET=proxy; export const POST=proxy;
