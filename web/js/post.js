// Final picture: contact shadows in corners and under things, then colour grading.
import { THREE } from './core.js';
const VS = 'varying vec2 vUv;void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
export function createPost(r) {
  const mk = (o) => new THREE.WebGLRenderTarget(4, 4, o), A = mk({ type: THREE.HalfFloatType, samples: 4 }), B = mk({ depthBuffer: false }), B2 = mk({ depthBuffer: false }); A.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const u = { tC: { value: A.texture }, tZ: { value: A.depthTexture }, tA: { value: B2.texture }, tB: { value: B.texture }, uI: { value: new THREE.Matrix4() }, uPx: { value: new THREE.Vector2() }, uP: { value: new THREE.Vector4() }, uK: { value: 1 }, uS: { value: .35 } };
  const LZ = 'uniform sampler2D tZ;uniform vec4 uP;float lz(vec2 q){float d=texture2D(tZ,q).r;return uP.x*uP.y/(uP.y-d*(uP.y-uP.x));}';
  const ao = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 vUv;uniform vec2 uPx;${LZ}
    vec3 P(vec2 q){q=(floor(q/uPx+.25)+.5)*uPx;return vec3((q*2.-1.)*uP.zw,1.)*lz(q);}
    void main(){vec3 p=P(vUv);if(p.z>260.){gl_FragColor=vec4(1.);return;}vec3 a=P(vUv+vec2(uPx.x,0.))-p,b=p-P(vUv-vec2(uPx.x,0.)),c=P(vUv+vec2(0.,uPx.y))-p,d=p-P(vUv-vec2(0.,uPx.y));vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(c.z)<abs(d.z)?c:d;vec3 n=normalize(cross(dy,dx));if(n.z>0.)n=-n;
      float r=1.5,s=0.,ph=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832;vec2 sc=r/(p.z*uP.zw*2.);sc=min(sc,vec2(.16,.22));
      for(int i=0;i<10;i++){float t=(float(i)+.5)/10.,g=float(i)*2.39996+ph;vec3 v=P(vUv+vec2(cos(g),sin(g))*sc*t*t)-p;float vv=dot(v,v);s+=max(0.,dot(v,n)-.02-.0025*p.z)/(vv+.06)*step(vv,r*r*2.);}
      float o=max(0.,1.-s*.147);gl_FragColor=vec4(vec3(mix(o,1.,smoothstep(90.,260.,p.z))),1.);}` });
  // the grain of the shadows is smoothed at half size, a quarter of the points
  const blur = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 vUv;uniform sampler2D tB;uniform vec2 uPx;${LZ}
    void main(){float z=lz(vUv),s=0.,w=0.;for(int i=0;i<4;i++)for(int j=0;j<4;j++){vec2 q=vUv+(vec2(i,j)-1.5)*uPx*2.;float k=1./(.03+abs(lz(q)-z)/z*9.);s+=texture2D(tB,q).r*k;w+=k;}gl_FragColor=vec4(vec3(s/w),1.);}` });
  const out = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 vUv;uniform sampler2D tC,tA;uniform vec2 uPx;uniform float uK,uS;${LZ}
    void main(){vec3 c=texture2D(tC,vUv).rgb;{vec3 a=(texture2D(tC,vUv+vec2(uPx.x,0.)).rgb+texture2D(tC,vUv-vec2(uPx.x,0.)).rgb+texture2D(tC,vUv+vec2(0.,uPx.y)).rgb+texture2D(tC,vUv-vec2(0.,uPx.y)).rgb)*.25;c+=clamp(c-a,-.3*c,.3*c)*uS;}float z=lz(vUv),s=0.,w=0.;for(int i=0;i<2;i++)for(int j=0;j<2;j++){vec2 q=vUv+(vec2(i,j)-.5)*uPx*2.;float k=1./(.03+abs(lz(q)-z)/z*9.);s+=texture2D(tA,q).r*k;w+=k;}float o=s/w;c*=mix(vec3(1.),mix(vec3(.10,.09,.085),vec3(1.),o),uK);
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.1);vec2 v=vUv-.5;c*=1.-dot(v,v)*.28;gl_FragColor=vec4(max(c,0.),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  // light level: no contact shadows, one short pass with the same sharpening and colours
  const lite = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, depthTest: false, depthWrite: false, fragmentShader: `varying vec2 vUv;uniform sampler2D tC;uniform vec2 uPx;uniform float uS;
    void main(){vec3 c=texture2D(tC,vUv).rgb,a=(texture2D(tC,vUv+uPx*vec2(.75,.25)).rgb+texture2D(tC,vUv-vec2(.75,.25)*uPx).rgb+texture2D(tC,vUv+uPx*vec2(-.25,.75)).rgb+texture2D(tC,vUv+uPx*vec2(.25,-.75)).rgb)*.25;c+=clamp((c-a)*1.4,-.3*c,.3*c)*uS;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.12);vec2 v=vUv-.5;c*=.97-dot(v,v)*.28;gl_FragColor=vec4(max(c,0.),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }); let lt = false;
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sc = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), ao); q.frustumCulled = false; sc.add(q); const v = new THREE.Vector2();
  return { warm(scene, c) { r.setRenderTarget(A); const p = r.compileAsync(scene, c); r.setRenderTarget(null); return p; }, level(l, ratio) { lt = l < 1; const n = l === 2 && ratio < 1.5 ? 4 : 2; /* on fine screens the pixels are too small to need more */ if (A.samples !== n) { A.samples = n; A.dispose(); } u.uS.value = ratio < 1 ? .75 : ratio < 1.3 ? .5 : .35; }, render(scene, c) { r.getDrawingBufferSize(v); if (A.width !== v.x || A.height !== v.y) { A.setSize(v.x, v.y); B.setSize(v.x >> 1, v.y >> 1); B2.setSize(v.x >> 1, v.y >> 1); } u.uPx.value.set(1 / v.x, 1 / v.y); const t = Math.tan(c.fov * Math.PI / 360); u.uP.value.set(c.near, c.far, t * c.aspect, t); r.setRenderTarget(A); r.render(scene, c); const au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; if (!lt) { q.material = ao; r.setRenderTarget(B); r.render(sc, cam); q.material = blur; r.setRenderTarget(B2); r.render(sc, cam); } q.material = lt ? lite : out; r.setRenderTarget(null); r.render(sc, cam); r.shadowMap.autoUpdate = au; } };
}
