import{a as Tt,b as wn,c as nt,d as xl,e as vl}from"./chunk-VKUY7EPL.js";/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */var kl=0,cc=1,Vl=2;var lc=1,Hl=2,Rn=3,Vn=0,Ke=1,de=2,Wn=0,wi=1,ci=2,hc=3,uc=4,Gl=5,si=100,Wl=101,Xl=102,ql=103,Yl=104,Zl=200,$l=201,Jl=202,Kl=203,Gr=204,Wr=205,jl=206,Ql=207,th=208,eh=209,nh=210,ih=211,sh=212,rh=213,oh=214,xo=0,vo=1,_o=2,Ti=3,yo=4,Mo=5,bo=6,So=7,dc=0,ah=1,ch=2,Xn=0,lh=1,hh=2,uh=3,dh=4,fh=5,ph=6,mh=7;var fc=300,Pi=301,Li=302,wo=303,To=304,Ks=306,Xr=1e3,ii=1001,qr=1002,Ve=1003,gh=1004;var js=1005;var Ze=1006,Eo=1007;var li=1008;var In=1009,pc=1010,mc=1011,us=1012,Ao=1013,hi=1014,bn=1015,ds=1016,Co=1017,Ro=1018,fs=1020,gc=35902,xc=35899,vc=1021,_c=1022,xn=1023,rs=1026,ps=1027,Io=1028,Po=1029,yc=1030,Lo=1031;var Do=1033,Qs=33776,tr=33777,er=33778,nr=33779,Uo=35840,Fo=35841,No=35842,Oo=35843,Bo=36196,zo=37492,ko=37496,Vo=37808,Ho=37809,Go=37810,Wo=37811,Xo=37812,qo=37813,Yo=37814,Zo=37815,$o=37816,Jo=37817,Ko=37818,jo=37819,Qo=37820,ta=37821,ea=36492,na=36494,ia=36495,sa=36283,ra=36284,oa=36285,aa=36286;var Ls=2300,Yr=2301,Hr=2302,ec=2400,nc=2401,ic=2402;var xh=3200,vh=3201;var _h=0,yh=1,qn="",cn="srgb",Ei="srgb-linear",Ds="linear",ae="srgb";var Si=7680;var sc=519,Mh=512,bh=513,Sh=514,Mc=515,wh=516,Th=517,Eh=518,Ah=519,rc=35044,Ne=35048;var bc="300 es",Mn=2e3,Us=2001;var Hn=class{addEventListener(t,e){this._listeners===void 0&&(this._listeners={});let n=this._listeners;n[t]===void 0&&(n[t]=[]),n[t].indexOf(e)===-1&&n[t].push(e)}hasEventListener(t,e){let n=this._listeners;return n===void 0?!1:n[t]!==void 0&&n[t].indexOf(e)!==-1}removeEventListener(t,e){let n=this._listeners;if(n===void 0)return;let s=n[t];if(s!==void 0){let r=s.indexOf(e);r!==-1&&s.splice(r,1)}}dispatchEvent(t){let e=this._listeners;if(e===void 0)return;let n=e[t.type];if(n!==void 0){t.target=this;let s=n.slice(0);for(let r=0,o=s.length;r<o;r++)s[r].call(this,t);t.target=null}}},Be=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];var Ra=Math.PI/180,Zr=180/Math.PI;function ir(){let i=Math.random()*4294967295|0,t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(Be[i&255]+Be[i>>8&255]+Be[i>>16&255]+Be[i>>24&255]+"-"+Be[t&255]+Be[t>>8&255]+"-"+Be[t>>16&15|64]+Be[t>>24&255]+"-"+Be[e&63|128]+Be[e>>8&255]+"-"+Be[e>>16&255]+Be[e>>24&255]+Be[n&255]+Be[n>>8&255]+Be[n>>16&255]+Be[n>>24&255]).toLowerCase()}function Zt(i,t,e){return Math.max(t,Math.min(e,i))}function pd(i,t){return(i%t+t)%t}function Ia(i,t,e){return(1-e)*i+e*t}function Ts(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return i/4294967295;case Uint16Array:return i/65535;case Uint8Array:return i/255;case Int32Array:return Math.max(i/2147483647,-1);case Int16Array:return Math.max(i/32767,-1);case Int8Array:return Math.max(i/127,-1);default:throw new Error("Invalid component type.")}}function Qe(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return Math.round(i*4294967295);case Uint16Array:return Math.round(i*65535);case Uint8Array:return Math.round(i*255);case Int32Array:return Math.round(i*2147483647);case Int16Array:return Math.round(i*32767);case Int8Array:return Math.round(i*127);default:throw new Error("Invalid component type.")}}var $t=class i{constructor(t=0,e=0){i.prototype.isVector2=!0,this.x=t,this.y=e}get width(){return this.x}set width(t){this.x=t}get height(){return this.y}set height(t){this.y=t}set(t,e){return this.x=t,this.y=e,this}setScalar(t){return this.x=t,this.y=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y)}copy(t){return this.x=t.x,this.y=t.y,this}add(t){return this.x+=t.x,this.y+=t.y,this}addScalar(t){return this.x+=t,this.y+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this}subScalar(t){return this.x-=t,this.y-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this}multiply(t){return this.x*=t.x,this.y*=t.y,this}multiplyScalar(t){return this.x*=t,this.y*=t,this}divide(t){return this.x/=t.x,this.y/=t.y,this}divideScalar(t){return this.multiplyScalar(1/t)}applyMatrix3(t){let e=this.x,n=this.y,s=t.elements;return this.x=s[0]*e+s[3]*n+s[6],this.y=s[1]*e+s[4]*n+s[7],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this}clamp(t,e){return this.x=Zt(this.x,t.x,e.x),this.y=Zt(this.y,t.y,e.y),this}clampScalar(t,e){return this.x=Zt(this.x,t,e),this.y=Zt(this.y,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Zt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(t){return this.x*t.x+this.y*t.y}cross(t){return this.x*t.y-this.y*t.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let n=this.dot(t)/e;return Math.acos(Zt(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,n=this.y-t.y;return e*e+n*n}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this}equals(t){return t.x===this.x&&t.y===this.y}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this}rotateAround(t,e){let n=Math.cos(e),s=Math.sin(e),r=this.x-t.x,o=this.y-t.y;return this.x=r*n-o*s+t.x,this.y=r*s+o*n+t.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}},ln=class{constructor(t=0,e=0,n=0,s=1){this.isQuaternion=!0,this._x=t,this._y=e,this._z=n,this._w=s}static slerpFlat(t,e,n,s,r,o,a){let c=n[s+0],l=n[s+1],u=n[s+2],h=n[s+3],d=r[o+0],p=r[o+1],g=r[o+2],x=r[o+3];if(a===0){t[e+0]=c,t[e+1]=l,t[e+2]=u,t[e+3]=h;return}if(a===1){t[e+0]=d,t[e+1]=p,t[e+2]=g,t[e+3]=x;return}if(h!==x||c!==d||l!==p||u!==g){let m=1-a,f=c*d+l*p+u*g+h*x,y=f>=0?1:-1,b=1-f*f;if(b>Number.EPSILON){let S=Math.sqrt(b),w=Math.atan2(S,f*y);m=Math.sin(m*w)/S,a=Math.sin(a*w)/S}let v=a*y;if(c=c*m+d*v,l=l*m+p*v,u=u*m+g*v,h=h*m+x*v,m===1-a){let S=1/Math.sqrt(c*c+l*l+u*u+h*h);c*=S,l*=S,u*=S,h*=S}}t[e]=c,t[e+1]=l,t[e+2]=u,t[e+3]=h}static multiplyQuaternionsFlat(t,e,n,s,r,o){let a=n[s],c=n[s+1],l=n[s+2],u=n[s+3],h=r[o],d=r[o+1],p=r[o+2],g=r[o+3];return t[e]=a*g+u*h+c*p-l*d,t[e+1]=c*g+u*d+l*h-a*p,t[e+2]=l*g+u*p+a*d-c*h,t[e+3]=u*g-a*h-c*d-l*p,t}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get w(){return this._w}set w(t){this._w=t,this._onChangeCallback()}set(t,e,n,s){return this._x=t,this._y=e,this._z=n,this._w=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(t){return this._x=t.x,this._y=t.y,this._z=t.z,this._w=t.w,this._onChangeCallback(),this}setFromEuler(t,e=!0){let n=t._x,s=t._y,r=t._z,o=t._order,a=Math.cos,c=Math.sin,l=a(n/2),u=a(s/2),h=a(r/2),d=c(n/2),p=c(s/2),g=c(r/2);switch(o){case"XYZ":this._x=d*u*h+l*p*g,this._y=l*p*h-d*u*g,this._z=l*u*g+d*p*h,this._w=l*u*h-d*p*g;break;case"YXZ":this._x=d*u*h+l*p*g,this._y=l*p*h-d*u*g,this._z=l*u*g-d*p*h,this._w=l*u*h+d*p*g;break;case"ZXY":this._x=d*u*h-l*p*g,this._y=l*p*h+d*u*g,this._z=l*u*g+d*p*h,this._w=l*u*h-d*p*g;break;case"ZYX":this._x=d*u*h-l*p*g,this._y=l*p*h+d*u*g,this._z=l*u*g-d*p*h,this._w=l*u*h+d*p*g;break;case"YZX":this._x=d*u*h+l*p*g,this._y=l*p*h+d*u*g,this._z=l*u*g-d*p*h,this._w=l*u*h-d*p*g;break;case"XZY":this._x=d*u*h-l*p*g,this._y=l*p*h-d*u*g,this._z=l*u*g+d*p*h,this._w=l*u*h+d*p*g;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+o)}return e===!0&&this._onChangeCallback(),this}setFromAxisAngle(t,e){let n=e/2,s=Math.sin(n);return this._x=t.x*s,this._y=t.y*s,this._z=t.z*s,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(t){let e=t.elements,n=e[0],s=e[4],r=e[8],o=e[1],a=e[5],c=e[9],l=e[2],u=e[6],h=e[10],d=n+a+h;if(d>0){let p=.5/Math.sqrt(d+1);this._w=.25/p,this._x=(u-c)*p,this._y=(r-l)*p,this._z=(o-s)*p}else if(n>a&&n>h){let p=2*Math.sqrt(1+n-a-h);this._w=(u-c)/p,this._x=.25*p,this._y=(s+o)/p,this._z=(r+l)/p}else if(a>h){let p=2*Math.sqrt(1+a-n-h);this._w=(r-l)/p,this._x=(s+o)/p,this._y=.25*p,this._z=(c+u)/p}else{let p=2*Math.sqrt(1+h-n-a);this._w=(o-s)/p,this._x=(r+l)/p,this._y=(c+u)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(t,e){let n=t.dot(e)+1;return n<1e-8?(n=0,Math.abs(t.x)>Math.abs(t.z)?(this._x=-t.y,this._y=t.x,this._z=0,this._w=n):(this._x=0,this._y=-t.z,this._z=t.y,this._w=n)):(this._x=t.y*e.z-t.z*e.y,this._y=t.z*e.x-t.x*e.z,this._z=t.x*e.y-t.y*e.x,this._w=n),this.normalize()}angleTo(t){return 2*Math.acos(Math.abs(Zt(this.dot(t),-1,1)))}rotateTowards(t,e){let n=this.angleTo(t);if(n===0)return this;let s=Math.min(1,e/n);return this.slerp(t,s),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(t){return this._x*t._x+this._y*t._y+this._z*t._z+this._w*t._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let t=this.length();return t===0?(this._x=0,this._y=0,this._z=0,this._w=1):(t=1/t,this._x=this._x*t,this._y=this._y*t,this._z=this._z*t,this._w=this._w*t),this._onChangeCallback(),this}multiply(t){return this.multiplyQuaternions(this,t)}premultiply(t){return this.multiplyQuaternions(t,this)}multiplyQuaternions(t,e){let n=t._x,s=t._y,r=t._z,o=t._w,a=e._x,c=e._y,l=e._z,u=e._w;return this._x=n*u+o*a+s*l-r*c,this._y=s*u+o*c+r*a-n*l,this._z=r*u+o*l+n*c-s*a,this._w=o*u-n*a-s*c-r*l,this._onChangeCallback(),this}slerp(t,e){if(e===0)return this;if(e===1)return this.copy(t);let n=this._x,s=this._y,r=this._z,o=this._w,a=o*t._w+n*t._x+s*t._y+r*t._z;if(a<0?(this._w=-t._w,this._x=-t._x,this._y=-t._y,this._z=-t._z,a=-a):this.copy(t),a>=1)return this._w=o,this._x=n,this._y=s,this._z=r,this;let c=1-a*a;if(c<=Number.EPSILON){let p=1-e;return this._w=p*o+e*this._w,this._x=p*n+e*this._x,this._y=p*s+e*this._y,this._z=p*r+e*this._z,this.normalize(),this}let l=Math.sqrt(c),u=Math.atan2(l,a),h=Math.sin((1-e)*u)/l,d=Math.sin(e*u)/l;return this._w=o*h+this._w*d,this._x=n*h+this._x*d,this._y=s*h+this._y*d,this._z=r*h+this._z*d,this._onChangeCallback(),this}slerpQuaternions(t,e,n){return this.copy(t).slerp(e,n)}random(){let t=2*Math.PI*Math.random(),e=2*Math.PI*Math.random(),n=Math.random(),s=Math.sqrt(1-n),r=Math.sqrt(n);return this.set(s*Math.sin(t),s*Math.cos(t),r*Math.sin(e),r*Math.cos(e))}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._w===this._w}fromArray(t,e=0){return this._x=t[e],this._y=t[e+1],this._z=t[e+2],this._w=t[e+3],this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._w,t}fromBufferAttribute(t,e){return this._x=t.getX(e),this._y=t.getY(e),this._z=t.getZ(e),this._w=t.getW(e),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}},H=class i{constructor(t=0,e=0,n=0){i.prototype.isVector3=!0,this.x=t,this.y=e,this.z=n}set(t,e,n){return n===void 0&&(n=this.z),this.x=t,this.y=e,this.z=n,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this}multiplyVectors(t,e){return this.x=t.x*e.x,this.y=t.y*e.y,this.z=t.z*e.z,this}applyEuler(t){return this.applyQuaternion(_l.setFromEuler(t))}applyAxisAngle(t,e){return this.applyQuaternion(_l.setFromAxisAngle(t,e))}applyMatrix3(t){let e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[3]*n+r[6]*s,this.y=r[1]*e+r[4]*n+r[7]*s,this.z=r[2]*e+r[5]*n+r[8]*s,this}applyNormalMatrix(t){return this.applyMatrix3(t).normalize()}applyMatrix4(t){let e=this.x,n=this.y,s=this.z,r=t.elements,o=1/(r[3]*e+r[7]*n+r[11]*s+r[15]);return this.x=(r[0]*e+r[4]*n+r[8]*s+r[12])*o,this.y=(r[1]*e+r[5]*n+r[9]*s+r[13])*o,this.z=(r[2]*e+r[6]*n+r[10]*s+r[14])*o,this}applyQuaternion(t){let e=this.x,n=this.y,s=this.z,r=t.x,o=t.y,a=t.z,c=t.w,l=2*(o*s-a*n),u=2*(a*e-r*s),h=2*(r*n-o*e);return this.x=e+c*l+o*h-a*u,this.y=n+c*u+a*l-r*h,this.z=s+c*h+r*u-o*l,this}project(t){return this.applyMatrix4(t.matrixWorldInverse).applyMatrix4(t.projectionMatrix)}unproject(t){return this.applyMatrix4(t.projectionMatrixInverse).applyMatrix4(t.matrixWorld)}transformDirection(t){let e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[4]*n+r[8]*s,this.y=r[1]*e+r[5]*n+r[9]*s,this.z=r[2]*e+r[6]*n+r[10]*s,this.normalize()}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this}divideScalar(t){return this.multiplyScalar(1/t)}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this}clamp(t,e){return this.x=Zt(this.x,t.x,e.x),this.y=Zt(this.y,t.y,e.y),this.z=Zt(this.z,t.z,e.z),this}clampScalar(t,e){return this.x=Zt(this.x,t,e),this.y=Zt(this.y,t,e),this.z=Zt(this.z,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Zt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this}cross(t){return this.crossVectors(this,t)}crossVectors(t,e){let n=t.x,s=t.y,r=t.z,o=e.x,a=e.y,c=e.z;return this.x=s*c-r*a,this.y=r*o-n*c,this.z=n*a-s*o,this}projectOnVector(t){let e=t.lengthSq();if(e===0)return this.set(0,0,0);let n=t.dot(this)/e;return this.copy(t).multiplyScalar(n)}projectOnPlane(t){return Pa.copy(this).projectOnVector(t),this.sub(Pa)}reflect(t){return this.sub(Pa.copy(t).multiplyScalar(2*this.dot(t)))}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let n=this.dot(t)/e;return Math.acos(Zt(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,n=this.y-t.y,s=this.z-t.z;return e*e+n*n+s*s}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)+Math.abs(this.z-t.z)}setFromSpherical(t){return this.setFromSphericalCoords(t.radius,t.phi,t.theta)}setFromSphericalCoords(t,e,n){let s=Math.sin(e)*t;return this.x=s*Math.sin(n),this.y=Math.cos(e)*t,this.z=s*Math.cos(n),this}setFromCylindrical(t){return this.setFromCylindricalCoords(t.radius,t.theta,t.y)}setFromCylindricalCoords(t,e,n){return this.x=t*Math.sin(e),this.y=n,this.z=t*Math.cos(e),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this}setFromMatrixScale(t){let e=this.setFromMatrixColumn(t,0).length(),n=this.setFromMatrixColumn(t,1).length(),s=this.setFromMatrixColumn(t,2).length();return this.x=e,this.y=n,this.z=s,this}setFromMatrixColumn(t,e){return this.fromArray(t.elements,e*4)}setFromMatrix3Column(t,e){return this.fromArray(t.elements,e*3)}setFromEuler(t){return this.x=t._x,this.y=t._y,this.z=t._z,this}setFromColor(t){return this.x=t.r,this.y=t.g,this.z=t.b,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){let t=Math.random()*Math.PI*2,e=Math.random()*2-1,n=Math.sqrt(1-e*e);return this.x=n*Math.cos(t),this.y=e,this.z=n*Math.sin(t),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}},Pa=new H,_l=new ln,Gt=class i{constructor(t,e,n,s,r,o,a,c,l){i.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,o,a,c,l)}set(t,e,n,s,r,o,a,c,l){let u=this.elements;return u[0]=t,u[1]=s,u[2]=a,u[3]=e,u[4]=r,u[5]=c,u[6]=n,u[7]=o,u[8]=l,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(t){let e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],this}extractBasis(t,e,n){return t.setFromMatrix3Column(this,0),e.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(t){let e=t.elements;return this.set(e[0],e[4],e[8],e[1],e[5],e[9],e[2],e[6],e[10]),this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let n=t.elements,s=e.elements,r=this.elements,o=n[0],a=n[3],c=n[6],l=n[1],u=n[4],h=n[7],d=n[2],p=n[5],g=n[8],x=s[0],m=s[3],f=s[6],y=s[1],b=s[4],v=s[7],S=s[2],w=s[5],C=s[8];return r[0]=o*x+a*y+c*S,r[3]=o*m+a*b+c*w,r[6]=o*f+a*v+c*C,r[1]=l*x+u*y+h*S,r[4]=l*m+u*b+h*w,r[7]=l*f+u*v+h*C,r[2]=d*x+p*y+g*S,r[5]=d*m+p*b+g*w,r[8]=d*f+p*v+g*C,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[3]*=t,e[6]*=t,e[1]*=t,e[4]*=t,e[7]*=t,e[2]*=t,e[5]*=t,e[8]*=t,this}determinant(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],c=t[6],l=t[7],u=t[8];return e*o*u-e*a*l-n*r*u+n*a*c+s*r*l-s*o*c}invert(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],c=t[6],l=t[7],u=t[8],h=u*o-a*l,d=a*c-u*r,p=l*r-o*c,g=e*h+n*d+s*p;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);let x=1/g;return t[0]=h*x,t[1]=(s*l-u*n)*x,t[2]=(a*n-s*o)*x,t[3]=d*x,t[4]=(u*e-s*c)*x,t[5]=(s*r-a*e)*x,t[6]=p*x,t[7]=(n*c-l*e)*x,t[8]=(o*e-n*r)*x,this}transpose(){let t,e=this.elements;return t=e[1],e[1]=e[3],e[3]=t,t=e[2],e[2]=e[6],e[6]=t,t=e[5],e[5]=e[7],e[7]=t,this}getNormalMatrix(t){return this.setFromMatrix4(t).invert().transpose()}transposeIntoArray(t){let e=this.elements;return t[0]=e[0],t[1]=e[3],t[2]=e[6],t[3]=e[1],t[4]=e[4],t[5]=e[7],t[6]=e[2],t[7]=e[5],t[8]=e[8],this}setUvTransform(t,e,n,s,r,o,a){let c=Math.cos(r),l=Math.sin(r);return this.set(n*c,n*l,-n*(c*o+l*a)+o+t,-s*l,s*c,-s*(-l*o+c*a)+a+e,0,0,1),this}scale(t,e){return this.premultiply(La.makeScale(t,e)),this}rotate(t){return this.premultiply(La.makeRotation(-t)),this}translate(t,e){return this.premultiply(La.makeTranslation(t,e)),this}makeTranslation(t,e){return t.isVector2?this.set(1,0,t.x,0,1,t.y,0,0,1):this.set(1,0,t,0,1,e,0,0,1),this}makeRotation(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,n,e,0,0,0,1),this}makeScale(t,e){return this.set(t,0,0,0,e,0,0,0,1),this}equals(t){let e=this.elements,n=t.elements;for(let s=0;s<9;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<9;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){let n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t}clone(){return new this.constructor().fromArray(this.elements)}},La=new Gt;function Sc(i){for(let t=i.length-1;t>=0;--t)if(i[t]>=65535)return!0;return!1}function Fs(i){return document.createElementNS("http://www.w3.org/1999/xhtml",i)}function Ch(){let i=Fs("canvas");return i.style.display="block",i}var yl={};function os(i){i in yl||(yl[i]=!0,console.warn(i))}function Rh(i,t,e){return new Promise(function(n,s){function r(){switch(i.clientWaitSync(t,i.SYNC_FLUSH_COMMANDS_BIT,0)){case i.WAIT_FAILED:s();break;case i.TIMEOUT_EXPIRED:setTimeout(r,e);break;default:n()}}setTimeout(r,e)})}var Ml=new Gt().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),bl=new Gt().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function md(){let i={enabled:!0,workingColorSpace:Ei,spaces:{},convert:function(s,r,o){return this.enabled===!1||r===o||!r||!o||(this.spaces[r].transfer===ae&&(s.r=kn(s.r),s.g=kn(s.g),s.b=kn(s.b)),this.spaces[r].primaries!==this.spaces[o].primaries&&(s.applyMatrix3(this.spaces[r].toXYZ),s.applyMatrix3(this.spaces[o].fromXYZ)),this.spaces[o].transfer===ae&&(s.r=ss(s.r),s.g=ss(s.g),s.b=ss(s.b))),s},workingToColorSpace:function(s,r){return this.convert(s,this.workingColorSpace,r)},colorSpaceToWorking:function(s,r){return this.convert(s,r,this.workingColorSpace)},getPrimaries:function(s){return this.spaces[s].primaries},getTransfer:function(s){return s===qn?Ds:this.spaces[s].transfer},getToneMappingMode:function(s){return this.spaces[s].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(s,r=this.workingColorSpace){return s.fromArray(this.spaces[r].luminanceCoefficients)},define:function(s){Object.assign(this.spaces,s)},_getMatrix:function(s,r,o){return s.copy(this.spaces[r].toXYZ).multiply(this.spaces[o].fromXYZ)},_getDrawingBufferColorSpace:function(s){return this.spaces[s].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(s=this.workingColorSpace){return this.spaces[s].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(s,r){return os("THREE.ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),i.workingToColorSpace(s,r)},toWorkingColorSpace:function(s,r){return os("THREE.ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),i.colorSpaceToWorking(s,r)}},t=[.64,.33,.3,.6,.15,.06],e=[.2126,.7152,.0722],n=[.3127,.329];return i.define({[Ei]:{primaries:t,whitePoint:n,transfer:Ds,toXYZ:Ml,fromXYZ:bl,luminanceCoefficients:e,workingColorSpaceConfig:{unpackColorSpace:cn},outputColorSpaceConfig:{drawingBufferColorSpace:cn}},[cn]:{primaries:t,whitePoint:n,transfer:ae,toXYZ:Ml,fromXYZ:bl,luminanceCoefficients:e,outputColorSpaceConfig:{drawingBufferColorSpace:cn}}}),i}var Qt=md();function kn(i){return i<.04045?i*.0773993808:Math.pow(i*.9478672986+.0521327014,2.4)}function ss(i){return i<.0031308?i*12.92:1.055*Math.pow(i,.41666)-.055}var Xi,$r=class{static getDataURL(t,e="image/png"){if(/^data:/i.test(t.src)||typeof HTMLCanvasElement>"u")return t.src;let n;if(t instanceof HTMLCanvasElement)n=t;else{Xi===void 0&&(Xi=Fs("canvas")),Xi.width=t.width,Xi.height=t.height;let s=Xi.getContext("2d");t instanceof ImageData?s.putImageData(t,0,0):s.drawImage(t,0,0,t.width,t.height),n=Xi}return n.toDataURL(e)}static sRGBToLinear(t){if(typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap){let e=Fs("canvas");e.width=t.width,e.height=t.height;let n=e.getContext("2d");n.drawImage(t,0,0,t.width,t.height);let s=n.getImageData(0,0,t.width,t.height),r=s.data;for(let o=0;o<r.length;o++)r[o]=kn(r[o]/255)*255;return n.putImageData(s,0,0),e}else if(t.data){let e=t.data.slice(0);for(let n=0;n<e.length;n++)e instanceof Uint8Array||e instanceof Uint8ClampedArray?e[n]=Math.floor(kn(e[n]/255)*255):e[n]=kn(e[n]);return{data:e,width:t.width,height:t.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),t}},gd=0,as=class{constructor(t=null){this.isSource=!0,Object.defineProperty(this,"id",{value:gd++}),this.uuid=ir(),this.data=t,this.dataReady=!0,this.version=0}getSize(t){let e=this.data;return typeof HTMLVideoElement<"u"&&e instanceof HTMLVideoElement?t.set(e.videoWidth,e.videoHeight,0):e instanceof VideoFrame?t.set(e.displayHeight,e.displayWidth,0):e!==null?t.set(e.width,e.height,e.depth||0):t.set(0,0,0),t}set needsUpdate(t){t===!0&&this.version++}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.images[this.uuid]!==void 0)return t.images[this.uuid];let n={uuid:this.uuid,url:""},s=this.data;if(s!==null){let r;if(Array.isArray(s)){r=[];for(let o=0,a=s.length;o<a;o++)s[o].isDataTexture?r.push(Da(s[o].image)):r.push(Da(s[o]))}else r=Da(s);n.url=r}return e||(t.images[this.uuid]=n),n}};function Da(i){return typeof HTMLImageElement<"u"&&i instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&i instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&i instanceof ImageBitmap?$r.getDataURL(i):i.data?{data:Array.from(i.data),width:i.width,height:i.height,type:i.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}var xd=0,Ua=new H,$e=class i extends Hn{constructor(t=i.DEFAULT_IMAGE,e=i.DEFAULT_MAPPING,n=ii,s=ii,r=Ze,o=li,a=xn,c=In,l=i.DEFAULT_ANISOTROPY,u=qn){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:xd++}),this.uuid=ir(),this.name="",this.source=new as(t),this.mipmaps=[],this.mapping=e,this.channel=0,this.wrapS=n,this.wrapT=s,this.magFilter=r,this.minFilter=o,this.anisotropy=l,this.format=a,this.internalFormat=null,this.type=c,this.offset=new $t(0,0),this.repeat=new $t(1,1),this.center=new $t(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new Gt,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=u,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(t&&t.depth&&t.depth>1),this.pmremVersion=0}get width(){return this.source.getSize(Ua).x}get height(){return this.source.getSize(Ua).y}get depth(){return this.source.getSize(Ua).z}get image(){return this.source.data}set image(t=null){this.source.data=t}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(t){return this.name=t.name,this.source=t.source,this.mipmaps=t.mipmaps.slice(0),this.mapping=t.mapping,this.channel=t.channel,this.wrapS=t.wrapS,this.wrapT=t.wrapT,this.magFilter=t.magFilter,this.minFilter=t.minFilter,this.anisotropy=t.anisotropy,this.format=t.format,this.internalFormat=t.internalFormat,this.type=t.type,this.offset.copy(t.offset),this.repeat.copy(t.repeat),this.center.copy(t.center),this.rotation=t.rotation,this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrix.copy(t.matrix),this.generateMipmaps=t.generateMipmaps,this.premultiplyAlpha=t.premultiplyAlpha,this.flipY=t.flipY,this.unpackAlignment=t.unpackAlignment,this.colorSpace=t.colorSpace,this.renderTarget=t.renderTarget,this.isRenderTargetTexture=t.isRenderTargetTexture,this.isArrayTexture=t.isArrayTexture,this.userData=JSON.parse(JSON.stringify(t.userData)),this.needsUpdate=!0,this}setValues(t){for(let e in t){let n=t[e];if(n===void 0){console.warn(`THREE.Texture.setValues(): parameter '${e}' has value of undefined.`);continue}let s=this[e];if(s===void 0){console.warn(`THREE.Texture.setValues(): property '${e}' does not exist.`);continue}s&&n&&s.isVector2&&n.isVector2||s&&n&&s.isVector3&&n.isVector3||s&&n&&s.isMatrix3&&n.isMatrix3?s.copy(n):this[e]=n}}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.textures[this.uuid]!==void 0)return t.textures[this.uuid];let n={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(t).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),e||(t.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(t){if(this.mapping!==fc)return t;if(t.applyMatrix3(this.matrix),t.x<0||t.x>1)switch(this.wrapS){case Xr:t.x=t.x-Math.floor(t.x);break;case ii:t.x=t.x<0?0:1;break;case qr:Math.abs(Math.floor(t.x)%2)===1?t.x=Math.ceil(t.x)-t.x:t.x=t.x-Math.floor(t.x);break}if(t.y<0||t.y>1)switch(this.wrapT){case Xr:t.y=t.y-Math.floor(t.y);break;case ii:t.y=t.y<0?0:1;break;case qr:Math.abs(Math.floor(t.y)%2)===1?t.y=Math.ceil(t.y)-t.y:t.y=t.y-Math.floor(t.y);break}return this.flipY&&(t.y=1-t.y),t}set needsUpdate(t){t===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(t){t===!0&&this.pmremVersion++}};$e.DEFAULT_IMAGE=null;$e.DEFAULT_MAPPING=fc;$e.DEFAULT_ANISOTROPY=1;var ue=class i{constructor(t=0,e=0,n=0,s=1){i.prototype.isVector4=!0,this.x=t,this.y=e,this.z=n,this.w=s}get width(){return this.z}set width(t){this.z=t}get height(){return this.w}set height(t){this.w=t}set(t,e,n,s){return this.x=t,this.y=e,this.z=n,this.w=s,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this.w=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setW(t){return this.w=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;case 3:this.w=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this.w=t.w!==void 0?t.w:1,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this.w+=t.w,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this.w+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this.w=t.w+e.w,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this.w+=t.w*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this.w-=t.w,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this.w-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this.w=t.w-e.w,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this.w*=t.w,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this.w*=t,this}applyMatrix4(t){let e=this.x,n=this.y,s=this.z,r=this.w,o=t.elements;return this.x=o[0]*e+o[4]*n+o[8]*s+o[12]*r,this.y=o[1]*e+o[5]*n+o[9]*s+o[13]*r,this.z=o[2]*e+o[6]*n+o[10]*s+o[14]*r,this.w=o[3]*e+o[7]*n+o[11]*s+o[15]*r,this}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this.w/=t.w,this}divideScalar(t){return this.multiplyScalar(1/t)}setAxisAngleFromQuaternion(t){this.w=2*Math.acos(t.w);let e=Math.sqrt(1-t.w*t.w);return e<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=t.x/e,this.y=t.y/e,this.z=t.z/e),this}setAxisAngleFromRotationMatrix(t){let e,n,s,r,c=t.elements,l=c[0],u=c[4],h=c[8],d=c[1],p=c[5],g=c[9],x=c[2],m=c[6],f=c[10];if(Math.abs(u-d)<.01&&Math.abs(h-x)<.01&&Math.abs(g-m)<.01){if(Math.abs(u+d)<.1&&Math.abs(h+x)<.1&&Math.abs(g+m)<.1&&Math.abs(l+p+f-3)<.1)return this.set(1,0,0,0),this;e=Math.PI;let b=(l+1)/2,v=(p+1)/2,S=(f+1)/2,w=(u+d)/4,C=(h+x)/4,I=(g+m)/4;return b>v&&b>S?b<.01?(n=0,s=.707106781,r=.707106781):(n=Math.sqrt(b),s=w/n,r=C/n):v>S?v<.01?(n=.707106781,s=0,r=.707106781):(s=Math.sqrt(v),n=w/s,r=I/s):S<.01?(n=.707106781,s=.707106781,r=0):(r=Math.sqrt(S),n=C/r,s=I/r),this.set(n,s,r,e),this}let y=Math.sqrt((m-g)*(m-g)+(h-x)*(h-x)+(d-u)*(d-u));return Math.abs(y)<.001&&(y=1),this.x=(m-g)/y,this.y=(h-x)/y,this.z=(d-u)/y,this.w=Math.acos((l+p+f-1)/2),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this.w=e[15],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this.w=Math.min(this.w,t.w),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this.w=Math.max(this.w,t.w),this}clamp(t,e){return this.x=Zt(this.x,t.x,e.x),this.y=Zt(this.y,t.y,e.y),this.z=Zt(this.z,t.z,e.z),this.w=Zt(this.w,t.w,e.w),this}clampScalar(t,e){return this.x=Zt(this.x,t,e),this.y=Zt(this.y,t,e),this.z=Zt(this.z,t,e),this.w=Zt(this.w,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Zt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z+this.w*t.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this.w+=(t.w-this.w)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this.w=t.w+(e.w-t.w)*n,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z&&t.w===this.w}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this.w=t[e+3],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t[e+3]=this.w,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this.w=t.getW(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}},Jr=class extends Hn{constructor(t=1,e=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Ze,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},n),this.isRenderTarget=!0,this.width=t,this.height=e,this.depth=n.depth,this.scissor=new ue(0,0,t,e),this.scissorTest=!1,this.viewport=new ue(0,0,t,e);let s={width:t,height:e,depth:n.depth},r=new $e(s);this.textures=[];let o=n.count;for(let a=0;a<o;a++)this.textures[a]=r.clone(),this.textures[a].isRenderTargetTexture=!0,this.textures[a].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview}_setTextureOptions(t={}){let e={minFilter:Ze,generateMipmaps:!1,flipY:!1,internalFormat:null};t.mapping!==void 0&&(e.mapping=t.mapping),t.wrapS!==void 0&&(e.wrapS=t.wrapS),t.wrapT!==void 0&&(e.wrapT=t.wrapT),t.wrapR!==void 0&&(e.wrapR=t.wrapR),t.magFilter!==void 0&&(e.magFilter=t.magFilter),t.minFilter!==void 0&&(e.minFilter=t.minFilter),t.format!==void 0&&(e.format=t.format),t.type!==void 0&&(e.type=t.type),t.anisotropy!==void 0&&(e.anisotropy=t.anisotropy),t.colorSpace!==void 0&&(e.colorSpace=t.colorSpace),t.flipY!==void 0&&(e.flipY=t.flipY),t.generateMipmaps!==void 0&&(e.generateMipmaps=t.generateMipmaps),t.internalFormat!==void 0&&(e.internalFormat=t.internalFormat);for(let n=0;n<this.textures.length;n++)this.textures[n].setValues(e)}get texture(){return this.textures[0]}set texture(t){this.textures[0]=t}set depthTexture(t){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),t!==null&&(t.renderTarget=this),this._depthTexture=t}get depthTexture(){return this._depthTexture}setSize(t,e,n=1){if(this.width!==t||this.height!==e||this.depth!==n){this.width=t,this.height=e,this.depth=n;for(let s=0,r=this.textures.length;s<r;s++)this.textures[s].image.width=t,this.textures[s].image.height=e,this.textures[s].image.depth=n,this.textures[s].isArrayTexture=this.textures[s].image.depth>1;this.dispose()}this.viewport.set(0,0,t,e),this.scissor.set(0,0,t,e)}clone(){return new this.constructor().copy(this)}copy(t){this.width=t.width,this.height=t.height,this.depth=t.depth,this.scissor.copy(t.scissor),this.scissorTest=t.scissorTest,this.viewport.copy(t.viewport),this.textures.length=0;for(let e=0,n=t.textures.length;e<n;e++){this.textures[e]=t.textures[e].clone(),this.textures[e].isRenderTargetTexture=!0,this.textures[e].renderTarget=this;let s=Object.assign({},t.textures[e].image);this.textures[e].source=new as(s)}return this.depthBuffer=t.depthBuffer,this.stencilBuffer=t.stencilBuffer,this.resolveDepthBuffer=t.resolveDepthBuffer,this.resolveStencilBuffer=t.resolveStencilBuffer,t.depthTexture!==null&&(this.depthTexture=t.depthTexture.clone()),this.samples=t.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}},En=class extends Jr{constructor(t=1,e=1,n={}){super(t,e,n),this.isWebGLRenderTarget=!0}},Ns=class extends $e{constructor(t=null,e=1,n=1,s=1){super(null),this.isDataArrayTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=Ve,this.minFilter=Ve,this.wrapR=ii,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(t){this.layerUpdates.add(t)}clearLayerUpdates(){this.layerUpdates.clear()}};var Kr=class extends $e{constructor(t=null,e=1,n=1,s=1){super(null),this.isData3DTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=Ve,this.minFilter=Ve,this.wrapR=ii,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};var An=class{constructor(t=new H(1/0,1/0,1/0),e=new H(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=t,this.max=e}set(t,e){return this.min.copy(t),this.max.copy(e),this}setFromArray(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e+=3)this.expandByPoint(vn.fromArray(t,e));return this}setFromBufferAttribute(t){this.makeEmpty();for(let e=0,n=t.count;e<n;e++)this.expandByPoint(vn.fromBufferAttribute(t,e));return this}setFromPoints(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e++)this.expandByPoint(t[e]);return this}setFromCenterAndSize(t,e){let n=vn.copy(e).multiplyScalar(.5);return this.min.copy(t).sub(n),this.max.copy(t).add(n),this}setFromObject(t,e=!1){return this.makeEmpty(),this.expandByObject(t,e)}clone(){return new this.constructor().copy(this)}copy(t){return this.min.copy(t.min),this.max.copy(t.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(t){return this.isEmpty()?t.set(0,0,0):t.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(t){return this.isEmpty()?t.set(0,0,0):t.subVectors(this.max,this.min)}expandByPoint(t){return this.min.min(t),this.max.max(t),this}expandByVector(t){return this.min.sub(t),this.max.add(t),this}expandByScalar(t){return this.min.addScalar(-t),this.max.addScalar(t),this}expandByObject(t,e=!1){t.updateWorldMatrix(!1,!1);let n=t.geometry;if(n!==void 0){let r=n.getAttribute("position");if(e===!0&&r!==void 0&&t.isInstancedMesh!==!0)for(let o=0,a=r.count;o<a;o++)t.isMesh===!0?t.getVertexPosition(o,vn):vn.fromBufferAttribute(r,o),vn.applyMatrix4(t.matrixWorld),this.expandByPoint(vn);else t.boundingBox!==void 0?(t.boundingBox===null&&t.computeBoundingBox(),yr.copy(t.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),yr.copy(n.boundingBox)),yr.applyMatrix4(t.matrixWorld),this.union(yr)}let s=t.children;for(let r=0,o=s.length;r<o;r++)this.expandByObject(s[r],e);return this}containsPoint(t){return t.x>=this.min.x&&t.x<=this.max.x&&t.y>=this.min.y&&t.y<=this.max.y&&t.z>=this.min.z&&t.z<=this.max.z}containsBox(t){return this.min.x<=t.min.x&&t.max.x<=this.max.x&&this.min.y<=t.min.y&&t.max.y<=this.max.y&&this.min.z<=t.min.z&&t.max.z<=this.max.z}getParameter(t,e){return e.set((t.x-this.min.x)/(this.max.x-this.min.x),(t.y-this.min.y)/(this.max.y-this.min.y),(t.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(t){return t.max.x>=this.min.x&&t.min.x<=this.max.x&&t.max.y>=this.min.y&&t.min.y<=this.max.y&&t.max.z>=this.min.z&&t.min.z<=this.max.z}intersectsSphere(t){return this.clampPoint(t.center,vn),vn.distanceToSquared(t.center)<=t.radius*t.radius}intersectsPlane(t){let e,n;return t.normal.x>0?(e=t.normal.x*this.min.x,n=t.normal.x*this.max.x):(e=t.normal.x*this.max.x,n=t.normal.x*this.min.x),t.normal.y>0?(e+=t.normal.y*this.min.y,n+=t.normal.y*this.max.y):(e+=t.normal.y*this.max.y,n+=t.normal.y*this.min.y),t.normal.z>0?(e+=t.normal.z*this.min.z,n+=t.normal.z*this.max.z):(e+=t.normal.z*this.max.z,n+=t.normal.z*this.min.z),e<=-t.constant&&n>=-t.constant}intersectsTriangle(t){if(this.isEmpty())return!1;this.getCenter(Es),Mr.subVectors(this.max,Es),qi.subVectors(t.a,Es),Yi.subVectors(t.b,Es),Zi.subVectors(t.c,Es),Jn.subVectors(Yi,qi),Kn.subVectors(Zi,Yi),_i.subVectors(qi,Zi);let e=[0,-Jn.z,Jn.y,0,-Kn.z,Kn.y,0,-_i.z,_i.y,Jn.z,0,-Jn.x,Kn.z,0,-Kn.x,_i.z,0,-_i.x,-Jn.y,Jn.x,0,-Kn.y,Kn.x,0,-_i.y,_i.x,0];return!Fa(e,qi,Yi,Zi,Mr)||(e=[1,0,0,0,1,0,0,0,1],!Fa(e,qi,Yi,Zi,Mr))?!1:(br.crossVectors(Jn,Kn),e=[br.x,br.y,br.z],Fa(e,qi,Yi,Zi,Mr))}clampPoint(t,e){return e.copy(t).clamp(this.min,this.max)}distanceToPoint(t){return this.clampPoint(t,vn).distanceTo(t)}getBoundingSphere(t){return this.isEmpty()?t.makeEmpty():(this.getCenter(t.center),t.radius=this.getSize(vn).length()*.5),t}intersect(t){return this.min.max(t.min),this.max.min(t.max),this.isEmpty()&&this.makeEmpty(),this}union(t){return this.min.min(t.min),this.max.max(t.max),this}applyMatrix4(t){return this.isEmpty()?this:(Un[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(t),Un[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(t),Un[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(t),Un[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(t),Un[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(t),Un[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(t),Un[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(t),Un[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(t),this.setFromPoints(Un),this)}translate(t){return this.min.add(t),this.max.add(t),this}equals(t){return t.min.equals(this.min)&&t.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(t){return this.min.fromArray(t.min),this.max.fromArray(t.max),this}},Un=[new H,new H,new H,new H,new H,new H,new H,new H],vn=new H,yr=new An,qi=new H,Yi=new H,Zi=new H,Jn=new H,Kn=new H,_i=new H,Es=new H,Mr=new H,br=new H,yi=new H;function Fa(i,t,e,n,s){for(let r=0,o=i.length-3;r<=o;r+=3){yi.fromArray(i,r);let a=s.x*Math.abs(yi.x)+s.y*Math.abs(yi.y)+s.z*Math.abs(yi.z),c=t.dot(yi),l=e.dot(yi),u=n.dot(yi);if(Math.max(-Math.max(c,l,u),Math.min(c,l,u))>a)return!1}return!0}var vd=new An,As=new H,Na=new H,hn=class{constructor(t=new H,e=-1){this.isSphere=!0,this.center=t,this.radius=e}set(t,e){return this.center.copy(t),this.radius=e,this}setFromPoints(t,e){let n=this.center;e!==void 0?n.copy(e):vd.setFromPoints(t).getCenter(n);let s=0;for(let r=0,o=t.length;r<o;r++)s=Math.max(s,n.distanceToSquared(t[r]));return this.radius=Math.sqrt(s),this}copy(t){return this.center.copy(t.center),this.radius=t.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(t){return t.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(t){return t.distanceTo(this.center)-this.radius}intersectsSphere(t){let e=this.radius+t.radius;return t.center.distanceToSquared(this.center)<=e*e}intersectsBox(t){return t.intersectsSphere(this)}intersectsPlane(t){return Math.abs(t.distanceToPoint(this.center))<=this.radius}clampPoint(t,e){let n=this.center.distanceToSquared(t);return e.copy(t),n>this.radius*this.radius&&(e.sub(this.center).normalize(),e.multiplyScalar(this.radius).add(this.center)),e}getBoundingBox(t){return this.isEmpty()?(t.makeEmpty(),t):(t.set(this.center,this.center),t.expandByScalar(this.radius),t)}applyMatrix4(t){return this.center.applyMatrix4(t),this.radius=this.radius*t.getMaxScaleOnAxis(),this}translate(t){return this.center.add(t),this}expandByPoint(t){if(this.isEmpty())return this.center.copy(t),this.radius=0,this;As.subVectors(t,this.center);let e=As.lengthSq();if(e>this.radius*this.radius){let n=Math.sqrt(e),s=(n-this.radius)*.5;this.center.addScaledVector(As,s/n),this.radius+=s}return this}union(t){return t.isEmpty()?this:this.isEmpty()?(this.copy(t),this):(this.center.equals(t.center)===!0?this.radius=Math.max(this.radius,t.radius):(Na.subVectors(t.center,this.center).setLength(t.radius),this.expandByPoint(As.copy(t.center).add(Na)),this.expandByPoint(As.copy(t.center).sub(Na))),this)}equals(t){return t.center.equals(this.center)&&t.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(t){return this.radius=t.radius,this.center.fromArray(t.center),this}},Fn=new H,Oa=new H,Sr=new H,jn=new H,Ba=new H,wr=new H,za=new H,Os=class{constructor(t=new H,e=new H(0,0,-1)){this.origin=t,this.direction=e}set(t,e){return this.origin.copy(t),this.direction.copy(e),this}copy(t){return this.origin.copy(t.origin),this.direction.copy(t.direction),this}at(t,e){return e.copy(this.origin).addScaledVector(this.direction,t)}lookAt(t){return this.direction.copy(t).sub(this.origin).normalize(),this}recast(t){return this.origin.copy(this.at(t,Fn)),this}closestPointToPoint(t,e){e.subVectors(t,this.origin);let n=e.dot(this.direction);return n<0?e.copy(this.origin):e.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(t){return Math.sqrt(this.distanceSqToPoint(t))}distanceSqToPoint(t){let e=Fn.subVectors(t,this.origin).dot(this.direction);return e<0?this.origin.distanceToSquared(t):(Fn.copy(this.origin).addScaledVector(this.direction,e),Fn.distanceToSquared(t))}distanceSqToSegment(t,e,n,s){Oa.copy(t).add(e).multiplyScalar(.5),Sr.copy(e).sub(t).normalize(),jn.copy(this.origin).sub(Oa);let r=t.distanceTo(e)*.5,o=-this.direction.dot(Sr),a=jn.dot(this.direction),c=-jn.dot(Sr),l=jn.lengthSq(),u=Math.abs(1-o*o),h,d,p,g;if(u>0)if(h=o*c-a,d=o*a-c,g=r*u,h>=0)if(d>=-g)if(d<=g){let x=1/u;h*=x,d*=x,p=h*(h+o*d+2*a)+d*(o*h+d+2*c)+l}else d=r,h=Math.max(0,-(o*d+a)),p=-h*h+d*(d+2*c)+l;else d=-r,h=Math.max(0,-(o*d+a)),p=-h*h+d*(d+2*c)+l;else d<=-g?(h=Math.max(0,-(-o*r+a)),d=h>0?-r:Math.min(Math.max(-r,-c),r),p=-h*h+d*(d+2*c)+l):d<=g?(h=0,d=Math.min(Math.max(-r,-c),r),p=d*(d+2*c)+l):(h=Math.max(0,-(o*r+a)),d=h>0?r:Math.min(Math.max(-r,-c),r),p=-h*h+d*(d+2*c)+l);else d=o>0?-r:r,h=Math.max(0,-(o*d+a)),p=-h*h+d*(d+2*c)+l;return n&&n.copy(this.origin).addScaledVector(this.direction,h),s&&s.copy(Oa).addScaledVector(Sr,d),p}intersectSphere(t,e){Fn.subVectors(t.center,this.origin);let n=Fn.dot(this.direction),s=Fn.dot(Fn)-n*n,r=t.radius*t.radius;if(s>r)return null;let o=Math.sqrt(r-s),a=n-o,c=n+o;return c<0?null:a<0?this.at(c,e):this.at(a,e)}intersectsSphere(t){return t.radius<0?!1:this.distanceSqToPoint(t.center)<=t.radius*t.radius}distanceToPlane(t){let e=t.normal.dot(this.direction);if(e===0)return t.distanceToPoint(this.origin)===0?0:null;let n=-(this.origin.dot(t.normal)+t.constant)/e;return n>=0?n:null}intersectPlane(t,e){let n=this.distanceToPlane(t);return n===null?null:this.at(n,e)}intersectsPlane(t){let e=t.distanceToPoint(this.origin);return e===0||t.normal.dot(this.direction)*e<0}intersectBox(t,e){let n,s,r,o,a,c,l=1/this.direction.x,u=1/this.direction.y,h=1/this.direction.z,d=this.origin;return l>=0?(n=(t.min.x-d.x)*l,s=(t.max.x-d.x)*l):(n=(t.max.x-d.x)*l,s=(t.min.x-d.x)*l),u>=0?(r=(t.min.y-d.y)*u,o=(t.max.y-d.y)*u):(r=(t.max.y-d.y)*u,o=(t.min.y-d.y)*u),n>o||r>s||((r>n||isNaN(n))&&(n=r),(o<s||isNaN(s))&&(s=o),h>=0?(a=(t.min.z-d.z)*h,c=(t.max.z-d.z)*h):(a=(t.max.z-d.z)*h,c=(t.min.z-d.z)*h),n>c||a>s)||((a>n||n!==n)&&(n=a),(c<s||s!==s)&&(s=c),s<0)?null:this.at(n>=0?n:s,e)}intersectsBox(t){return this.intersectBox(t,Fn)!==null}intersectTriangle(t,e,n,s,r){Ba.subVectors(e,t),wr.subVectors(n,t),za.crossVectors(Ba,wr);let o=this.direction.dot(za),a;if(o>0){if(s)return null;a=1}else if(o<0)a=-1,o=-o;else return null;jn.subVectors(this.origin,t);let c=a*this.direction.dot(wr.crossVectors(jn,wr));if(c<0)return null;let l=a*this.direction.dot(Ba.cross(jn));if(l<0||c+l>o)return null;let u=-a*jn.dot(za);return u<0?null:this.at(u/o,r)}applyMatrix4(t){return this.origin.applyMatrix4(t),this.direction.transformDirection(t),this}equals(t){return t.origin.equals(this.origin)&&t.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}},jt=class i{constructor(t,e,n,s,r,o,a,c,l,u,h,d,p,g,x,m){i.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,o,a,c,l,u,h,d,p,g,x,m)}set(t,e,n,s,r,o,a,c,l,u,h,d,p,g,x,m){let f=this.elements;return f[0]=t,f[4]=e,f[8]=n,f[12]=s,f[1]=r,f[5]=o,f[9]=a,f[13]=c,f[2]=l,f[6]=u,f[10]=h,f[14]=d,f[3]=p,f[7]=g,f[11]=x,f[15]=m,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new i().fromArray(this.elements)}copy(t){let e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],e[9]=n[9],e[10]=n[10],e[11]=n[11],e[12]=n[12],e[13]=n[13],e[14]=n[14],e[15]=n[15],this}copyPosition(t){let e=this.elements,n=t.elements;return e[12]=n[12],e[13]=n[13],e[14]=n[14],this}setFromMatrix3(t){let e=t.elements;return this.set(e[0],e[3],e[6],0,e[1],e[4],e[7],0,e[2],e[5],e[8],0,0,0,0,1),this}extractBasis(t,e,n){return t.setFromMatrixColumn(this,0),e.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this}makeBasis(t,e,n){return this.set(t.x,e.x,n.x,0,t.y,e.y,n.y,0,t.z,e.z,n.z,0,0,0,0,1),this}extractRotation(t){let e=this.elements,n=t.elements,s=1/$i.setFromMatrixColumn(t,0).length(),r=1/$i.setFromMatrixColumn(t,1).length(),o=1/$i.setFromMatrixColumn(t,2).length();return e[0]=n[0]*s,e[1]=n[1]*s,e[2]=n[2]*s,e[3]=0,e[4]=n[4]*r,e[5]=n[5]*r,e[6]=n[6]*r,e[7]=0,e[8]=n[8]*o,e[9]=n[9]*o,e[10]=n[10]*o,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromEuler(t){let e=this.elements,n=t.x,s=t.y,r=t.z,o=Math.cos(n),a=Math.sin(n),c=Math.cos(s),l=Math.sin(s),u=Math.cos(r),h=Math.sin(r);if(t.order==="XYZ"){let d=o*u,p=o*h,g=a*u,x=a*h;e[0]=c*u,e[4]=-c*h,e[8]=l,e[1]=p+g*l,e[5]=d-x*l,e[9]=-a*c,e[2]=x-d*l,e[6]=g+p*l,e[10]=o*c}else if(t.order==="YXZ"){let d=c*u,p=c*h,g=l*u,x=l*h;e[0]=d+x*a,e[4]=g*a-p,e[8]=o*l,e[1]=o*h,e[5]=o*u,e[9]=-a,e[2]=p*a-g,e[6]=x+d*a,e[10]=o*c}else if(t.order==="ZXY"){let d=c*u,p=c*h,g=l*u,x=l*h;e[0]=d-x*a,e[4]=-o*h,e[8]=g+p*a,e[1]=p+g*a,e[5]=o*u,e[9]=x-d*a,e[2]=-o*l,e[6]=a,e[10]=o*c}else if(t.order==="ZYX"){let d=o*u,p=o*h,g=a*u,x=a*h;e[0]=c*u,e[4]=g*l-p,e[8]=d*l+x,e[1]=c*h,e[5]=x*l+d,e[9]=p*l-g,e[2]=-l,e[6]=a*c,e[10]=o*c}else if(t.order==="YZX"){let d=o*c,p=o*l,g=a*c,x=a*l;e[0]=c*u,e[4]=x-d*h,e[8]=g*h+p,e[1]=h,e[5]=o*u,e[9]=-a*u,e[2]=-l*u,e[6]=p*h+g,e[10]=d-x*h}else if(t.order==="XZY"){let d=o*c,p=o*l,g=a*c,x=a*l;e[0]=c*u,e[4]=-h,e[8]=l*u,e[1]=d*h+x,e[5]=o*u,e[9]=p*h-g,e[2]=g*h-p,e[6]=a*u,e[10]=x*h+d}return e[3]=0,e[7]=0,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromQuaternion(t){return this.compose(_d,t,yd)}lookAt(t,e,n){let s=this.elements;return on.subVectors(t,e),on.lengthSq()===0&&(on.z=1),on.normalize(),Qn.crossVectors(n,on),Qn.lengthSq()===0&&(Math.abs(n.z)===1?on.x+=1e-4:on.z+=1e-4,on.normalize(),Qn.crossVectors(n,on)),Qn.normalize(),Tr.crossVectors(on,Qn),s[0]=Qn.x,s[4]=Tr.x,s[8]=on.x,s[1]=Qn.y,s[5]=Tr.y,s[9]=on.y,s[2]=Qn.z,s[6]=Tr.z,s[10]=on.z,this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let n=t.elements,s=e.elements,r=this.elements,o=n[0],a=n[4],c=n[8],l=n[12],u=n[1],h=n[5],d=n[9],p=n[13],g=n[2],x=n[6],m=n[10],f=n[14],y=n[3],b=n[7],v=n[11],S=n[15],w=s[0],C=s[4],I=s[8],M=s[12],_=s[1],E=s[5],R=s[9],U=s[13],F=s[2],O=s[6],L=s[10],z=s[14],N=s[3],Y=s[7],j=s[11],Z=s[15];return r[0]=o*w+a*_+c*F+l*N,r[4]=o*C+a*E+c*O+l*Y,r[8]=o*I+a*R+c*L+l*j,r[12]=o*M+a*U+c*z+l*Z,r[1]=u*w+h*_+d*F+p*N,r[5]=u*C+h*E+d*O+p*Y,r[9]=u*I+h*R+d*L+p*j,r[13]=u*M+h*U+d*z+p*Z,r[2]=g*w+x*_+m*F+f*N,r[6]=g*C+x*E+m*O+f*Y,r[10]=g*I+x*R+m*L+f*j,r[14]=g*M+x*U+m*z+f*Z,r[3]=y*w+b*_+v*F+S*N,r[7]=y*C+b*E+v*O+S*Y,r[11]=y*I+b*R+v*L+S*j,r[15]=y*M+b*U+v*z+S*Z,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[4]*=t,e[8]*=t,e[12]*=t,e[1]*=t,e[5]*=t,e[9]*=t,e[13]*=t,e[2]*=t,e[6]*=t,e[10]*=t,e[14]*=t,e[3]*=t,e[7]*=t,e[11]*=t,e[15]*=t,this}determinant(){let t=this.elements,e=t[0],n=t[4],s=t[8],r=t[12],o=t[1],a=t[5],c=t[9],l=t[13],u=t[2],h=t[6],d=t[10],p=t[14],g=t[3],x=t[7],m=t[11],f=t[15];return g*(+r*c*h-s*l*h-r*a*d+n*l*d+s*a*p-n*c*p)+x*(+e*c*p-e*l*d+r*o*d-s*o*p+s*l*u-r*c*u)+m*(+e*l*h-e*a*p-r*o*h+n*o*p+r*a*u-n*l*u)+f*(-s*a*u-e*c*h+e*a*d+s*o*h-n*o*d+n*c*u)}transpose(){let t=this.elements,e;return e=t[1],t[1]=t[4],t[4]=e,e=t[2],t[2]=t[8],t[8]=e,e=t[6],t[6]=t[9],t[9]=e,e=t[3],t[3]=t[12],t[12]=e,e=t[7],t[7]=t[13],t[13]=e,e=t[11],t[11]=t[14],t[14]=e,this}setPosition(t,e,n){let s=this.elements;return t.isVector3?(s[12]=t.x,s[13]=t.y,s[14]=t.z):(s[12]=t,s[13]=e,s[14]=n),this}invert(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],c=t[6],l=t[7],u=t[8],h=t[9],d=t[10],p=t[11],g=t[12],x=t[13],m=t[14],f=t[15],y=h*m*l-x*d*l+x*c*p-a*m*p-h*c*f+a*d*f,b=g*d*l-u*m*l-g*c*p+o*m*p+u*c*f-o*d*f,v=u*x*l-g*h*l+g*a*p-o*x*p-u*a*f+o*h*f,S=g*h*c-u*x*c-g*a*d+o*x*d+u*a*m-o*h*m,w=e*y+n*b+s*v+r*S;if(w===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);let C=1/w;return t[0]=y*C,t[1]=(x*d*r-h*m*r-x*s*p+n*m*p+h*s*f-n*d*f)*C,t[2]=(a*m*r-x*c*r+x*s*l-n*m*l-a*s*f+n*c*f)*C,t[3]=(h*c*r-a*d*r-h*s*l+n*d*l+a*s*p-n*c*p)*C,t[4]=b*C,t[5]=(u*m*r-g*d*r+g*s*p-e*m*p-u*s*f+e*d*f)*C,t[6]=(g*c*r-o*m*r-g*s*l+e*m*l+o*s*f-e*c*f)*C,t[7]=(o*d*r-u*c*r+u*s*l-e*d*l-o*s*p+e*c*p)*C,t[8]=v*C,t[9]=(g*h*r-u*x*r-g*n*p+e*x*p+u*n*f-e*h*f)*C,t[10]=(o*x*r-g*a*r+g*n*l-e*x*l-o*n*f+e*a*f)*C,t[11]=(u*a*r-o*h*r-u*n*l+e*h*l+o*n*p-e*a*p)*C,t[12]=S*C,t[13]=(u*x*s-g*h*s+g*n*d-e*x*d-u*n*m+e*h*m)*C,t[14]=(g*a*s-o*x*s-g*n*c+e*x*c+o*n*m-e*a*m)*C,t[15]=(o*h*s-u*a*s+u*n*c-e*h*c-o*n*d+e*a*d)*C,this}scale(t){let e=this.elements,n=t.x,s=t.y,r=t.z;return e[0]*=n,e[4]*=s,e[8]*=r,e[1]*=n,e[5]*=s,e[9]*=r,e[2]*=n,e[6]*=s,e[10]*=r,e[3]*=n,e[7]*=s,e[11]*=r,this}getMaxScaleOnAxis(){let t=this.elements,e=t[0]*t[0]+t[1]*t[1]+t[2]*t[2],n=t[4]*t[4]+t[5]*t[5]+t[6]*t[6],s=t[8]*t[8]+t[9]*t[9]+t[10]*t[10];return Math.sqrt(Math.max(e,n,s))}makeTranslation(t,e,n){return t.isVector3?this.set(1,0,0,t.x,0,1,0,t.y,0,0,1,t.z,0,0,0,1):this.set(1,0,0,t,0,1,0,e,0,0,1,n,0,0,0,1),this}makeRotationX(t){let e=Math.cos(t),n=Math.sin(t);return this.set(1,0,0,0,0,e,-n,0,0,n,e,0,0,0,0,1),this}makeRotationY(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,0,n,0,0,1,0,0,-n,0,e,0,0,0,0,1),this}makeRotationZ(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,0,n,e,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(t,e){let n=Math.cos(e),s=Math.sin(e),r=1-n,o=t.x,a=t.y,c=t.z,l=r*o,u=r*a;return this.set(l*o+n,l*a-s*c,l*c+s*a,0,l*a+s*c,u*a+n,u*c-s*o,0,l*c-s*a,u*c+s*o,r*c*c+n,0,0,0,0,1),this}makeScale(t,e,n){return this.set(t,0,0,0,0,e,0,0,0,0,n,0,0,0,0,1),this}makeShear(t,e,n,s,r,o){return this.set(1,n,r,0,t,1,o,0,e,s,1,0,0,0,0,1),this}compose(t,e,n){let s=this.elements,r=e._x,o=e._y,a=e._z,c=e._w,l=r+r,u=o+o,h=a+a,d=r*l,p=r*u,g=r*h,x=o*u,m=o*h,f=a*h,y=c*l,b=c*u,v=c*h,S=n.x,w=n.y,C=n.z;return s[0]=(1-(x+f))*S,s[1]=(p+v)*S,s[2]=(g-b)*S,s[3]=0,s[4]=(p-v)*w,s[5]=(1-(d+f))*w,s[6]=(m+y)*w,s[7]=0,s[8]=(g+b)*C,s[9]=(m-y)*C,s[10]=(1-(d+x))*C,s[11]=0,s[12]=t.x,s[13]=t.y,s[14]=t.z,s[15]=1,this}decompose(t,e,n){let s=this.elements,r=$i.set(s[0],s[1],s[2]).length(),o=$i.set(s[4],s[5],s[6]).length(),a=$i.set(s[8],s[9],s[10]).length();this.determinant()<0&&(r=-r),t.x=s[12],t.y=s[13],t.z=s[14],_n.copy(this);let l=1/r,u=1/o,h=1/a;return _n.elements[0]*=l,_n.elements[1]*=l,_n.elements[2]*=l,_n.elements[4]*=u,_n.elements[5]*=u,_n.elements[6]*=u,_n.elements[8]*=h,_n.elements[9]*=h,_n.elements[10]*=h,e.setFromRotationMatrix(_n),n.x=r,n.y=o,n.z=a,this}makePerspective(t,e,n,s,r,o,a=Mn,c=!1){let l=this.elements,u=2*r/(e-t),h=2*r/(n-s),d=(e+t)/(e-t),p=(n+s)/(n-s),g,x;if(c)g=r/(o-r),x=o*r/(o-r);else if(a===Mn)g=-(o+r)/(o-r),x=-2*o*r/(o-r);else if(a===Us)g=-o/(o-r),x=-o*r/(o-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+a);return l[0]=u,l[4]=0,l[8]=d,l[12]=0,l[1]=0,l[5]=h,l[9]=p,l[13]=0,l[2]=0,l[6]=0,l[10]=g,l[14]=x,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(t,e,n,s,r,o,a=Mn,c=!1){let l=this.elements,u=2/(e-t),h=2/(n-s),d=-(e+t)/(e-t),p=-(n+s)/(n-s),g,x;if(c)g=1/(o-r),x=o/(o-r);else if(a===Mn)g=-2/(o-r),x=-(o+r)/(o-r);else if(a===Us)g=-1/(o-r),x=-r/(o-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+a);return l[0]=u,l[4]=0,l[8]=0,l[12]=d,l[1]=0,l[5]=h,l[9]=0,l[13]=p,l[2]=0,l[6]=0,l[10]=g,l[14]=x,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(t){let e=this.elements,n=t.elements;for(let s=0;s<16;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<16;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){let n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t[e+9]=n[9],t[e+10]=n[10],t[e+11]=n[11],t[e+12]=n[12],t[e+13]=n[13],t[e+14]=n[14],t[e+15]=n[15],t}},$i=new H,_n=new jt,_d=new H(0,0,0),yd=new H(1,1,1),Qn=new H,Tr=new H,on=new H,Sl=new jt,wl=new ln,Cn=class i{constructor(t=0,e=0,n=0,s=i.DEFAULT_ORDER){this.isEuler=!0,this._x=t,this._y=e,this._z=n,this._order=s}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get order(){return this._order}set order(t){this._order=t,this._onChangeCallback()}set(t,e,n,s=this._order){return this._x=t,this._y=e,this._z=n,this._order=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(t){return this._x=t._x,this._y=t._y,this._z=t._z,this._order=t._order,this._onChangeCallback(),this}setFromRotationMatrix(t,e=this._order,n=!0){let s=t.elements,r=s[0],o=s[4],a=s[8],c=s[1],l=s[5],u=s[9],h=s[2],d=s[6],p=s[10];switch(e){case"XYZ":this._y=Math.asin(Zt(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(-u,p),this._z=Math.atan2(-o,r)):(this._x=Math.atan2(d,l),this._z=0);break;case"YXZ":this._x=Math.asin(-Zt(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(a,p),this._z=Math.atan2(c,l)):(this._y=Math.atan2(-h,r),this._z=0);break;case"ZXY":this._x=Math.asin(Zt(d,-1,1)),Math.abs(d)<.9999999?(this._y=Math.atan2(-h,p),this._z=Math.atan2(-o,l)):(this._y=0,this._z=Math.atan2(c,r));break;case"ZYX":this._y=Math.asin(-Zt(h,-1,1)),Math.abs(h)<.9999999?(this._x=Math.atan2(d,p),this._z=Math.atan2(c,r)):(this._x=0,this._z=Math.atan2(-o,l));break;case"YZX":this._z=Math.asin(Zt(c,-1,1)),Math.abs(c)<.9999999?(this._x=Math.atan2(-u,l),this._y=Math.atan2(-h,r)):(this._x=0,this._y=Math.atan2(a,p));break;case"XZY":this._z=Math.asin(-Zt(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(d,l),this._y=Math.atan2(a,r)):(this._x=Math.atan2(-u,p),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+e)}return this._order=e,n===!0&&this._onChangeCallback(),this}setFromQuaternion(t,e,n){return Sl.makeRotationFromQuaternion(t),this.setFromRotationMatrix(Sl,e,n)}setFromVector3(t,e=this._order){return this.set(t.x,t.y,t.z,e)}reorder(t){return wl.setFromEuler(this),this.setFromQuaternion(wl,t)}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._order===this._order}fromArray(t){return this._x=t[0],this._y=t[1],this._z=t[2],t[3]!==void 0&&(this._order=t[3]),this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._order,t}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}};Cn.DEFAULT_ORDER="XYZ";var Bs=class{constructor(){this.mask=1}set(t){this.mask=(1<<t|0)>>>0}enable(t){this.mask|=1<<t|0}enableAll(){this.mask=-1}toggle(t){this.mask^=1<<t|0}disable(t){this.mask&=~(1<<t|0)}disableAll(){this.mask=0}test(t){return(this.mask&t.mask)!==0}isEnabled(t){return(this.mask&(1<<t|0))!==0}},Md=0,Tl=new H,Ji=new ln,Nn=new jt,Er=new H,Cs=new H,bd=new H,Sd=new ln,El=new H(1,0,0),Al=new H(0,1,0),Cl=new H(0,0,1),Rl={type:"added"},wd={type:"removed"},Ki={type:"childadded",child:null},ka={type:"childremoved",child:null},we=class i extends Hn{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:Md++}),this.uuid=ir(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=i.DEFAULT_UP.clone();let t=new H,e=new Cn,n=new ln,s=new H(1,1,1);function r(){n.setFromEuler(e,!1)}function o(){e.setFromQuaternion(n,void 0,!1)}e._onChange(r),n._onChange(o),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:t},rotation:{configurable:!0,enumerable:!0,value:e},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:s},modelViewMatrix:{value:new jt},normalMatrix:{value:new Gt}}),this.matrix=new jt,this.matrixWorld=new jt,this.matrixAutoUpdate=i.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=i.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new Bs,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(t){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(t),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(t){return this.quaternion.premultiply(t),this}setRotationFromAxisAngle(t,e){this.quaternion.setFromAxisAngle(t,e)}setRotationFromEuler(t){this.quaternion.setFromEuler(t,!0)}setRotationFromMatrix(t){this.quaternion.setFromRotationMatrix(t)}setRotationFromQuaternion(t){this.quaternion.copy(t)}rotateOnAxis(t,e){return Ji.setFromAxisAngle(t,e),this.quaternion.multiply(Ji),this}rotateOnWorldAxis(t,e){return Ji.setFromAxisAngle(t,e),this.quaternion.premultiply(Ji),this}rotateX(t){return this.rotateOnAxis(El,t)}rotateY(t){return this.rotateOnAxis(Al,t)}rotateZ(t){return this.rotateOnAxis(Cl,t)}translateOnAxis(t,e){return Tl.copy(t).applyQuaternion(this.quaternion),this.position.add(Tl.multiplyScalar(e)),this}translateX(t){return this.translateOnAxis(El,t)}translateY(t){return this.translateOnAxis(Al,t)}translateZ(t){return this.translateOnAxis(Cl,t)}localToWorld(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(this.matrixWorld)}worldToLocal(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(Nn.copy(this.matrixWorld).invert())}lookAt(t,e,n){t.isVector3?Er.copy(t):Er.set(t,e,n);let s=this.parent;this.updateWorldMatrix(!0,!1),Cs.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?Nn.lookAt(Cs,Er,this.up):Nn.lookAt(Er,Cs,this.up),this.quaternion.setFromRotationMatrix(Nn),s&&(Nn.extractRotation(s.matrixWorld),Ji.setFromRotationMatrix(Nn),this.quaternion.premultiply(Ji.invert()))}add(t){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.add(arguments[e]);return this}return t===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",t),this):(t&&t.isObject3D?(t.removeFromParent(),t.parent=this,this.children.push(t),t.dispatchEvent(Rl),Ki.child=t,this.dispatchEvent(Ki),Ki.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",t),this)}remove(t){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}let e=this.children.indexOf(t);return e!==-1&&(t.parent=null,this.children.splice(e,1),t.dispatchEvent(wd),ka.child=t,this.dispatchEvent(ka),ka.child=null),this}removeFromParent(){let t=this.parent;return t!==null&&t.remove(this),this}clear(){return this.remove(...this.children)}attach(t){return this.updateWorldMatrix(!0,!1),Nn.copy(this.matrixWorld).invert(),t.parent!==null&&(t.parent.updateWorldMatrix(!0,!1),Nn.multiply(t.parent.matrixWorld)),t.applyMatrix4(Nn),t.removeFromParent(),t.parent=this,this.children.push(t),t.updateWorldMatrix(!1,!0),t.dispatchEvent(Rl),Ki.child=t,this.dispatchEvent(Ki),Ki.child=null,this}getObjectById(t){return this.getObjectByProperty("id",t)}getObjectByName(t){return this.getObjectByProperty("name",t)}getObjectByProperty(t,e){if(this[t]===e)return this;for(let n=0,s=this.children.length;n<s;n++){let o=this.children[n].getObjectByProperty(t,e);if(o!==void 0)return o}}getObjectsByProperty(t,e,n=[]){this[t]===e&&n.push(this);let s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].getObjectsByProperty(t,e,n);return n}getWorldPosition(t){return this.updateWorldMatrix(!0,!1),t.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Cs,t,bd),t}getWorldScale(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Cs,Sd,t),t}getWorldDirection(t){this.updateWorldMatrix(!0,!1);let e=this.matrixWorld.elements;return t.set(e[8],e[9],e[10]).normalize()}raycast(){}traverse(t){t(this);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverse(t)}traverseVisible(t){if(this.visible===!1)return;t(this);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverseVisible(t)}traverseAncestors(t){let e=this.parent;e!==null&&(t(e),e.traverseAncestors(t))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(t){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||t)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,t=!0);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].updateMatrixWorld(t)}updateWorldMatrix(t,e){let n=this.parent;if(t===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),e===!0){let s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].updateWorldMatrix(!1,!0)}}toJSON(t){let e=t===void 0||typeof t=="string",n={};e&&(t={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});let s={};s.uuid=this.uuid,s.type=this.type,this.name!==""&&(s.name=this.name),this.castShadow===!0&&(s.castShadow=!0),this.receiveShadow===!0&&(s.receiveShadow=!0),this.visible===!1&&(s.visible=!1),this.frustumCulled===!1&&(s.frustumCulled=!1),this.renderOrder!==0&&(s.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(s.userData=this.userData),s.layers=this.layers.mask,s.matrix=this.matrix.toArray(),s.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(s.matrixAutoUpdate=!1),this.isInstancedMesh&&(s.type="InstancedMesh",s.count=this.count,s.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(s.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(s.type="BatchedMesh",s.perObjectFrustumCulled=this.perObjectFrustumCulled,s.sortObjects=this.sortObjects,s.drawRanges=this._drawRanges,s.reservedRanges=this._reservedRanges,s.geometryInfo=this._geometryInfo.map(a=>({...a,boundingBox:a.boundingBox?a.boundingBox.toJSON():void 0,boundingSphere:a.boundingSphere?a.boundingSphere.toJSON():void 0})),s.instanceInfo=this._instanceInfo.map(a=>({...a})),s.availableInstanceIds=this._availableInstanceIds.slice(),s.availableGeometryIds=this._availableGeometryIds.slice(),s.nextIndexStart=this._nextIndexStart,s.nextVertexStart=this._nextVertexStart,s.geometryCount=this._geometryCount,s.maxInstanceCount=this._maxInstanceCount,s.maxVertexCount=this._maxVertexCount,s.maxIndexCount=this._maxIndexCount,s.geometryInitialized=this._geometryInitialized,s.matricesTexture=this._matricesTexture.toJSON(t),s.indirectTexture=this._indirectTexture.toJSON(t),this._colorsTexture!==null&&(s.colorsTexture=this._colorsTexture.toJSON(t)),this.boundingSphere!==null&&(s.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(s.boundingBox=this.boundingBox.toJSON()));function r(a,c){return a[c.uuid]===void 0&&(a[c.uuid]=c.toJSON(t)),c.uuid}if(this.isScene)this.background&&(this.background.isColor?s.background=this.background.toJSON():this.background.isTexture&&(s.background=this.background.toJSON(t).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(s.environment=this.environment.toJSON(t).uuid);else if(this.isMesh||this.isLine||this.isPoints){s.geometry=r(t.geometries,this.geometry);let a=this.geometry.parameters;if(a!==void 0&&a.shapes!==void 0){let c=a.shapes;if(Array.isArray(c))for(let l=0,u=c.length;l<u;l++){let h=c[l];r(t.shapes,h)}else r(t.shapes,c)}}if(this.isSkinnedMesh&&(s.bindMode=this.bindMode,s.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(t.skeletons,this.skeleton),s.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){let a=[];for(let c=0,l=this.material.length;c<l;c++)a.push(r(t.materials,this.material[c]));s.material=a}else s.material=r(t.materials,this.material);if(this.children.length>0){s.children=[];for(let a=0;a<this.children.length;a++)s.children.push(this.children[a].toJSON(t).object)}if(this.animations.length>0){s.animations=[];for(let a=0;a<this.animations.length;a++){let c=this.animations[a];s.animations.push(r(t.animations,c))}}if(e){let a=o(t.geometries),c=o(t.materials),l=o(t.textures),u=o(t.images),h=o(t.shapes),d=o(t.skeletons),p=o(t.animations),g=o(t.nodes);a.length>0&&(n.geometries=a),c.length>0&&(n.materials=c),l.length>0&&(n.textures=l),u.length>0&&(n.images=u),h.length>0&&(n.shapes=h),d.length>0&&(n.skeletons=d),p.length>0&&(n.animations=p),g.length>0&&(n.nodes=g)}return n.object=s,n;function o(a){let c=[];for(let l in a){let u=a[l];delete u.metadata,c.push(u)}return c}}clone(t){return new this.constructor().copy(this,t)}copy(t,e=!0){if(this.name=t.name,this.up.copy(t.up),this.position.copy(t.position),this.rotation.order=t.rotation.order,this.quaternion.copy(t.quaternion),this.scale.copy(t.scale),this.matrix.copy(t.matrix),this.matrixWorld.copy(t.matrixWorld),this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrixWorldAutoUpdate=t.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=t.matrixWorldNeedsUpdate,this.layers.mask=t.layers.mask,this.visible=t.visible,this.castShadow=t.castShadow,this.receiveShadow=t.receiveShadow,this.frustumCulled=t.frustumCulled,this.renderOrder=t.renderOrder,this.animations=t.animations.slice(),this.userData=JSON.parse(JSON.stringify(t.userData)),e===!0)for(let n=0;n<t.children.length;n++){let s=t.children[n];this.add(s.clone())}return this}};we.DEFAULT_UP=new H(0,1,0);we.DEFAULT_MATRIX_AUTO_UPDATE=!0;we.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;var yn=new H,On=new H,Va=new H,Bn=new H,ji=new H,Qi=new H,Il=new H,Ha=new H,Ga=new H,Wa=new H,Xa=new ue,qa=new ue,Ya=new ue,ni=class i{constructor(t=new H,e=new H,n=new H){this.a=t,this.b=e,this.c=n}static getNormal(t,e,n,s){s.subVectors(n,e),yn.subVectors(t,e),s.cross(yn);let r=s.lengthSq();return r>0?s.multiplyScalar(1/Math.sqrt(r)):s.set(0,0,0)}static getBarycoord(t,e,n,s,r){yn.subVectors(s,e),On.subVectors(n,e),Va.subVectors(t,e);let o=yn.dot(yn),a=yn.dot(On),c=yn.dot(Va),l=On.dot(On),u=On.dot(Va),h=o*l-a*a;if(h===0)return r.set(0,0,0),null;let d=1/h,p=(l*c-a*u)*d,g=(o*u-a*c)*d;return r.set(1-p-g,g,p)}static containsPoint(t,e,n,s){return this.getBarycoord(t,e,n,s,Bn)===null?!1:Bn.x>=0&&Bn.y>=0&&Bn.x+Bn.y<=1}static getInterpolation(t,e,n,s,r,o,a,c){return this.getBarycoord(t,e,n,s,Bn)===null?(c.x=0,c.y=0,"z"in c&&(c.z=0),"w"in c&&(c.w=0),null):(c.setScalar(0),c.addScaledVector(r,Bn.x),c.addScaledVector(o,Bn.y),c.addScaledVector(a,Bn.z),c)}static getInterpolatedAttribute(t,e,n,s,r,o){return Xa.setScalar(0),qa.setScalar(0),Ya.setScalar(0),Xa.fromBufferAttribute(t,e),qa.fromBufferAttribute(t,n),Ya.fromBufferAttribute(t,s),o.setScalar(0),o.addScaledVector(Xa,r.x),o.addScaledVector(qa,r.y),o.addScaledVector(Ya,r.z),o}static isFrontFacing(t,e,n,s){return yn.subVectors(n,e),On.subVectors(t,e),yn.cross(On).dot(s)<0}set(t,e,n){return this.a.copy(t),this.b.copy(e),this.c.copy(n),this}setFromPointsAndIndices(t,e,n,s){return this.a.copy(t[e]),this.b.copy(t[n]),this.c.copy(t[s]),this}setFromAttributeAndIndices(t,e,n,s){return this.a.fromBufferAttribute(t,e),this.b.fromBufferAttribute(t,n),this.c.fromBufferAttribute(t,s),this}clone(){return new this.constructor().copy(this)}copy(t){return this.a.copy(t.a),this.b.copy(t.b),this.c.copy(t.c),this}getArea(){return yn.subVectors(this.c,this.b),On.subVectors(this.a,this.b),yn.cross(On).length()*.5}getMidpoint(t){return t.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(t){return i.getNormal(this.a,this.b,this.c,t)}getPlane(t){return t.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(t,e){return i.getBarycoord(t,this.a,this.b,this.c,e)}getInterpolation(t,e,n,s,r){return i.getInterpolation(t,this.a,this.b,this.c,e,n,s,r)}containsPoint(t){return i.containsPoint(t,this.a,this.b,this.c)}isFrontFacing(t){return i.isFrontFacing(this.a,this.b,this.c,t)}intersectsBox(t){return t.intersectsTriangle(this)}closestPointToPoint(t,e){let n=this.a,s=this.b,r=this.c,o,a;ji.subVectors(s,n),Qi.subVectors(r,n),Ha.subVectors(t,n);let c=ji.dot(Ha),l=Qi.dot(Ha);if(c<=0&&l<=0)return e.copy(n);Ga.subVectors(t,s);let u=ji.dot(Ga),h=Qi.dot(Ga);if(u>=0&&h<=u)return e.copy(s);let d=c*h-u*l;if(d<=0&&c>=0&&u<=0)return o=c/(c-u),e.copy(n).addScaledVector(ji,o);Wa.subVectors(t,r);let p=ji.dot(Wa),g=Qi.dot(Wa);if(g>=0&&p<=g)return e.copy(r);let x=p*l-c*g;if(x<=0&&l>=0&&g<=0)return a=l/(l-g),e.copy(n).addScaledVector(Qi,a);let m=u*g-p*h;if(m<=0&&h-u>=0&&p-g>=0)return Il.subVectors(r,s),a=(h-u)/(h-u+(p-g)),e.copy(s).addScaledVector(Il,a);let f=1/(m+x+d);return o=x*f,a=d*f,e.copy(n).addScaledVector(ji,o).addScaledVector(Qi,a)}equals(t){return t.a.equals(this.a)&&t.b.equals(this.b)&&t.c.equals(this.c)}},Ih={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},ti={h:0,s:0,l:0},Ar={h:0,s:0,l:0};function Za(i,t,e){return e<0&&(e+=1),e>1&&(e-=1),e<1/6?i+(t-i)*6*e:e<1/2?t:e<2/3?i+(t-i)*6*(2/3-e):i}var Yt=class{constructor(t,e,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(t,e,n)}set(t,e,n){if(e===void 0&&n===void 0){let s=t;s&&s.isColor?this.copy(s):typeof s=="number"?this.setHex(s):typeof s=="string"&&this.setStyle(s)}else this.setRGB(t,e,n);return this}setScalar(t){return this.r=t,this.g=t,this.b=t,this}setHex(t,e=cn){return t=Math.floor(t),this.r=(t>>16&255)/255,this.g=(t>>8&255)/255,this.b=(t&255)/255,Qt.colorSpaceToWorking(this,e),this}setRGB(t,e,n,s=Qt.workingColorSpace){return this.r=t,this.g=e,this.b=n,Qt.colorSpaceToWorking(this,s),this}setHSL(t,e,n,s=Qt.workingColorSpace){if(t=pd(t,1),e=Zt(e,0,1),n=Zt(n,0,1),e===0)this.r=this.g=this.b=n;else{let r=n<=.5?n*(1+e):n+e-n*e,o=2*n-r;this.r=Za(o,r,t+1/3),this.g=Za(o,r,t),this.b=Za(o,r,t-1/3)}return Qt.colorSpaceToWorking(this,s),this}setStyle(t,e=cn){function n(r){r!==void 0&&parseFloat(r)<1&&console.warn("THREE.Color: Alpha component of "+t+" will be ignored.")}let s;if(s=/^(\w+)\(([^\)]*)\)/.exec(t)){let r,o=s[1],a=s[2];switch(o){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,e);if(r=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setRGB(Math.min(100,parseInt(r[1],10))/100,Math.min(100,parseInt(r[2],10))/100,Math.min(100,parseInt(r[3],10))/100,e);break;case"hsl":case"hsla":if(r=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,e);break;default:console.warn("THREE.Color: Unknown color model "+t)}}else if(s=/^\#([A-Fa-f\d]+)$/.exec(t)){let r=s[1],o=r.length;if(o===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,e);if(o===6)return this.setHex(parseInt(r,16),e);console.warn("THREE.Color: Invalid hex color "+t)}else if(t&&t.length>0)return this.setColorName(t,e);return this}setColorName(t,e=cn){let n=Ih[t.toLowerCase()];return n!==void 0?this.setHex(n,e):console.warn("THREE.Color: Unknown color "+t),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(t){return this.r=t.r,this.g=t.g,this.b=t.b,this}copySRGBToLinear(t){return this.r=kn(t.r),this.g=kn(t.g),this.b=kn(t.b),this}copyLinearToSRGB(t){return this.r=ss(t.r),this.g=ss(t.g),this.b=ss(t.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(t=cn){return Qt.workingToColorSpace(ze.copy(this),t),Math.round(Zt(ze.r*255,0,255))*65536+Math.round(Zt(ze.g*255,0,255))*256+Math.round(Zt(ze.b*255,0,255))}getHexString(t=cn){return("000000"+this.getHex(t).toString(16)).slice(-6)}getHSL(t,e=Qt.workingColorSpace){Qt.workingToColorSpace(ze.copy(this),e);let n=ze.r,s=ze.g,r=ze.b,o=Math.max(n,s,r),a=Math.min(n,s,r),c,l,u=(a+o)/2;if(a===o)c=0,l=0;else{let h=o-a;switch(l=u<=.5?h/(o+a):h/(2-o-a),o){case n:c=(s-r)/h+(s<r?6:0);break;case s:c=(r-n)/h+2;break;case r:c=(n-s)/h+4;break}c/=6}return t.h=c,t.s=l,t.l=u,t}getRGB(t,e=Qt.workingColorSpace){return Qt.workingToColorSpace(ze.copy(this),e),t.r=ze.r,t.g=ze.g,t.b=ze.b,t}getStyle(t=cn){Qt.workingToColorSpace(ze.copy(this),t);let e=ze.r,n=ze.g,s=ze.b;return t!==cn?`color(${t} ${e.toFixed(3)} ${n.toFixed(3)} ${s.toFixed(3)})`:`rgb(${Math.round(e*255)},${Math.round(n*255)},${Math.round(s*255)})`}offsetHSL(t,e,n){return this.getHSL(ti),this.setHSL(ti.h+t,ti.s+e,ti.l+n)}add(t){return this.r+=t.r,this.g+=t.g,this.b+=t.b,this}addColors(t,e){return this.r=t.r+e.r,this.g=t.g+e.g,this.b=t.b+e.b,this}addScalar(t){return this.r+=t,this.g+=t,this.b+=t,this}sub(t){return this.r=Math.max(0,this.r-t.r),this.g=Math.max(0,this.g-t.g),this.b=Math.max(0,this.b-t.b),this}multiply(t){return this.r*=t.r,this.g*=t.g,this.b*=t.b,this}multiplyScalar(t){return this.r*=t,this.g*=t,this.b*=t,this}lerp(t,e){return this.r+=(t.r-this.r)*e,this.g+=(t.g-this.g)*e,this.b+=(t.b-this.b)*e,this}lerpColors(t,e,n){return this.r=t.r+(e.r-t.r)*n,this.g=t.g+(e.g-t.g)*n,this.b=t.b+(e.b-t.b)*n,this}lerpHSL(t,e){this.getHSL(ti),t.getHSL(Ar);let n=Ia(ti.h,Ar.h,e),s=Ia(ti.s,Ar.s,e),r=Ia(ti.l,Ar.l,e);return this.setHSL(n,s,r),this}setFromVector3(t){return this.r=t.x,this.g=t.y,this.b=t.z,this}applyMatrix3(t){let e=this.r,n=this.g,s=this.b,r=t.elements;return this.r=r[0]*e+r[3]*n+r[6]*s,this.g=r[1]*e+r[4]*n+r[7]*s,this.b=r[2]*e+r[5]*n+r[8]*s,this}equals(t){return t.r===this.r&&t.g===this.g&&t.b===this.b}fromArray(t,e=0){return this.r=t[e],this.g=t[e+1],this.b=t[e+2],this}toArray(t=[],e=0){return t[e]=this.r,t[e+1]=this.g,t[e+2]=this.b,t}fromBufferAttribute(t,e){return this.r=t.getX(e),this.g=t.getY(e),this.b=t.getZ(e),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}},ze=new Yt;Yt.NAMES=Ih;var Td=0,ri=class extends Hn{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:Td++}),this.uuid=ir(),this.name="",this.type="Material",this.blending=wi,this.side=Vn,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=Gr,this.blendDst=Wr,this.blendEquation=si,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new Yt(0,0,0),this.blendAlpha=0,this.depthFunc=Ti,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=sc,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Si,this.stencilZFail=Si,this.stencilZPass=Si,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(t){this._alphaTest>0!=t>0&&this.version++,this._alphaTest=t}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(t){if(t!==void 0)for(let e in t){let n=t[e];if(n===void 0){console.warn(`THREE.Material: parameter '${e}' has value of undefined.`);continue}let s=this[e];if(s===void 0){console.warn(`THREE.Material: '${e}' is not a property of THREE.${this.type}.`);continue}s&&s.isColor?s.set(n):s&&s.isVector3&&n&&n.isVector3?s.copy(n):this[e]=n}}toJSON(t){let e=t===void 0||typeof t=="string";e&&(t={textures:{},images:{}});let n={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(t).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(t).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(t).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(t).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(t).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(t).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(t).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(t).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(t).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(t).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(t).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(t).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(t).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(t).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(t).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(t).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(t).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(t).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(t).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(t).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(t).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(t).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(t).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(t).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(t).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(t).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==wi&&(n.blending=this.blending),this.side!==Vn&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==Gr&&(n.blendSrc=this.blendSrc),this.blendDst!==Wr&&(n.blendDst=this.blendDst),this.blendEquation!==si&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==Ti&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==sc&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Si&&(n.stencilFail=this.stencilFail),this.stencilZFail!==Si&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==Si&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function s(r){let o=[];for(let a in r){let c=r[a];delete c.metadata,o.push(c)}return o}if(e){let r=s(t.textures),o=s(t.images);r.length>0&&(n.textures=r),o.length>0&&(n.images=o)}return n}clone(){return new this.constructor().copy(this)}copy(t){this.name=t.name,this.blending=t.blending,this.side=t.side,this.vertexColors=t.vertexColors,this.opacity=t.opacity,this.transparent=t.transparent,this.blendSrc=t.blendSrc,this.blendDst=t.blendDst,this.blendEquation=t.blendEquation,this.blendSrcAlpha=t.blendSrcAlpha,this.blendDstAlpha=t.blendDstAlpha,this.blendEquationAlpha=t.blendEquationAlpha,this.blendColor.copy(t.blendColor),this.blendAlpha=t.blendAlpha,this.depthFunc=t.depthFunc,this.depthTest=t.depthTest,this.depthWrite=t.depthWrite,this.stencilWriteMask=t.stencilWriteMask,this.stencilFunc=t.stencilFunc,this.stencilRef=t.stencilRef,this.stencilFuncMask=t.stencilFuncMask,this.stencilFail=t.stencilFail,this.stencilZFail=t.stencilZFail,this.stencilZPass=t.stencilZPass,this.stencilWrite=t.stencilWrite;let e=t.clippingPlanes,n=null;if(e!==null){let s=e.length;n=new Array(s);for(let r=0;r!==s;++r)n[r]=e[r].clone()}return this.clippingPlanes=n,this.clipIntersection=t.clipIntersection,this.clipShadows=t.clipShadows,this.shadowSide=t.shadowSide,this.colorWrite=t.colorWrite,this.precision=t.precision,this.polygonOffset=t.polygonOffset,this.polygonOffsetFactor=t.polygonOffsetFactor,this.polygonOffsetUnits=t.polygonOffsetUnits,this.dithering=t.dithering,this.alphaTest=t.alphaTest,this.alphaHash=t.alphaHash,this.alphaToCoverage=t.alphaToCoverage,this.premultipliedAlpha=t.premultipliedAlpha,this.forceSinglePass=t.forceSinglePass,this.visible=t.visible,this.toneMapped=t.toneMapped,this.userData=JSON.parse(JSON.stringify(t.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(t){t===!0&&this.version++}},zs=class extends ri{constructor(t){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new Yt(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Cn,this.combine=dc,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.lightMap=t.lightMap,this.lightMapIntensity=t.lightMapIntensity,this.aoMap=t.aoMap,this.aoMapIntensity=t.aoMapIntensity,this.specularMap=t.specularMap,this.alphaMap=t.alphaMap,this.envMap=t.envMap,this.envMapRotation.copy(t.envMapRotation),this.combine=t.combine,this.reflectivity=t.reflectivity,this.refractionRatio=t.refractionRatio,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.wireframeLinecap=t.wireframeLinecap,this.wireframeLinejoin=t.wireframeLinejoin,this.fog=t.fog,this}};var Ce=new H,Cr=new $t,Ed=0,tn=class{constructor(t,e,n=!1){if(Array.isArray(t))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:Ed++}),this.name="",this.array=t,this.itemSize=e,this.count=t!==void 0?t.length/e:0,this.normalized=n,this.usage=rc,this.updateRanges=[],this.gpuType=bn,this.version=0}onUploadCallback(){}set needsUpdate(t){t===!0&&this.version++}setUsage(t){return this.usage=t,this}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}copy(t){return this.name=t.name,this.array=new t.array.constructor(t.array),this.itemSize=t.itemSize,this.count=t.count,this.normalized=t.normalized,this.usage=t.usage,this.gpuType=t.gpuType,this}copyAt(t,e,n){t*=this.itemSize,n*=e.itemSize;for(let s=0,r=this.itemSize;s<r;s++)this.array[t+s]=e.array[n+s];return this}copyArray(t){return this.array.set(t),this}applyMatrix3(t){if(this.itemSize===2)for(let e=0,n=this.count;e<n;e++)Cr.fromBufferAttribute(this,e),Cr.applyMatrix3(t),this.setXY(e,Cr.x,Cr.y);else if(this.itemSize===3)for(let e=0,n=this.count;e<n;e++)Ce.fromBufferAttribute(this,e),Ce.applyMatrix3(t),this.setXYZ(e,Ce.x,Ce.y,Ce.z);return this}applyMatrix4(t){for(let e=0,n=this.count;e<n;e++)Ce.fromBufferAttribute(this,e),Ce.applyMatrix4(t),this.setXYZ(e,Ce.x,Ce.y,Ce.z);return this}applyNormalMatrix(t){for(let e=0,n=this.count;e<n;e++)Ce.fromBufferAttribute(this,e),Ce.applyNormalMatrix(t),this.setXYZ(e,Ce.x,Ce.y,Ce.z);return this}transformDirection(t){for(let e=0,n=this.count;e<n;e++)Ce.fromBufferAttribute(this,e),Ce.transformDirection(t),this.setXYZ(e,Ce.x,Ce.y,Ce.z);return this}set(t,e=0){return this.array.set(t,e),this}getComponent(t,e){let n=this.array[t*this.itemSize+e];return this.normalized&&(n=Ts(n,this.array)),n}setComponent(t,e,n){return this.normalized&&(n=Qe(n,this.array)),this.array[t*this.itemSize+e]=n,this}getX(t){let e=this.array[t*this.itemSize];return this.normalized&&(e=Ts(e,this.array)),e}setX(t,e){return this.normalized&&(e=Qe(e,this.array)),this.array[t*this.itemSize]=e,this}getY(t){let e=this.array[t*this.itemSize+1];return this.normalized&&(e=Ts(e,this.array)),e}setY(t,e){return this.normalized&&(e=Qe(e,this.array)),this.array[t*this.itemSize+1]=e,this}getZ(t){let e=this.array[t*this.itemSize+2];return this.normalized&&(e=Ts(e,this.array)),e}setZ(t,e){return this.normalized&&(e=Qe(e,this.array)),this.array[t*this.itemSize+2]=e,this}getW(t){let e=this.array[t*this.itemSize+3];return this.normalized&&(e=Ts(e,this.array)),e}setW(t,e){return this.normalized&&(e=Qe(e,this.array)),this.array[t*this.itemSize+3]=e,this}setXY(t,e,n){return t*=this.itemSize,this.normalized&&(e=Qe(e,this.array),n=Qe(n,this.array)),this.array[t+0]=e,this.array[t+1]=n,this}setXYZ(t,e,n,s){return t*=this.itemSize,this.normalized&&(e=Qe(e,this.array),n=Qe(n,this.array),s=Qe(s,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this}setXYZW(t,e,n,s,r){return t*=this.itemSize,this.normalized&&(e=Qe(e,this.array),n=Qe(n,this.array),s=Qe(s,this.array),r=Qe(r,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this.array[t+3]=r,this}onUpload(t){return this.onUploadCallback=t,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){let t={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(t.name=this.name),this.usage!==rc&&(t.usage=this.usage),t}};var ks=class extends tn{constructor(t,e,n){super(new Uint16Array(t),e,n)}};var Vs=class extends tn{constructor(t,e,n){super(new Uint32Array(t),e,n)}};var ce=class extends tn{constructor(t,e,n){super(new Float32Array(t),e,n)}},Ad=0,gn=new jt,$a=new we,ts=new H,an=new An,Rs=new An,Fe=new H,He=class i extends Hn{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:Ad++}),this.uuid=ir(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(t){return Array.isArray(t)?this.index=new(Sc(t)?Vs:ks)(t,1):this.index=t,this}setIndirect(t){return this.indirect=t,this}getIndirect(){return this.indirect}getAttribute(t){return this.attributes[t]}setAttribute(t,e){return this.attributes[t]=e,this}deleteAttribute(t){return delete this.attributes[t],this}hasAttribute(t){return this.attributes[t]!==void 0}addGroup(t,e,n=0){this.groups.push({start:t,count:e,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(t,e){this.drawRange.start=t,this.drawRange.count=e}applyMatrix4(t){let e=this.attributes.position;e!==void 0&&(e.applyMatrix4(t),e.needsUpdate=!0);let n=this.attributes.normal;if(n!==void 0){let r=new Gt().getNormalMatrix(t);n.applyNormalMatrix(r),n.needsUpdate=!0}let s=this.attributes.tangent;return s!==void 0&&(s.transformDirection(t),s.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(t){return gn.makeRotationFromQuaternion(t),this.applyMatrix4(gn),this}rotateX(t){return gn.makeRotationX(t),this.applyMatrix4(gn),this}rotateY(t){return gn.makeRotationY(t),this.applyMatrix4(gn),this}rotateZ(t){return gn.makeRotationZ(t),this.applyMatrix4(gn),this}translate(t,e,n){return gn.makeTranslation(t,e,n),this.applyMatrix4(gn),this}scale(t,e,n){return gn.makeScale(t,e,n),this.applyMatrix4(gn),this}lookAt(t){return $a.lookAt(t),$a.updateMatrix(),this.applyMatrix4($a.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(ts).negate(),this.translate(ts.x,ts.y,ts.z),this}setFromPoints(t){let e=this.getAttribute("position");if(e===void 0){let n=[];for(let s=0,r=t.length;s<r;s++){let o=t[s];n.push(o.x,o.y,o.z||0)}this.setAttribute("position",new ce(n,3))}else{let n=Math.min(t.length,e.count);for(let s=0;s<n;s++){let r=t[s];e.setXYZ(s,r.x,r.y,r.z||0)}t.length>e.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),e.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new An);let t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new H(-1/0,-1/0,-1/0),new H(1/0,1/0,1/0));return}if(t!==void 0){if(this.boundingBox.setFromBufferAttribute(t),e)for(let n=0,s=e.length;n<s;n++){let r=e[n];an.setFromBufferAttribute(r),this.morphTargetsRelative?(Fe.addVectors(this.boundingBox.min,an.min),this.boundingBox.expandByPoint(Fe),Fe.addVectors(this.boundingBox.max,an.max),this.boundingBox.expandByPoint(Fe)):(this.boundingBox.expandByPoint(an.min),this.boundingBox.expandByPoint(an.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new hn);let t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new H,1/0);return}if(t){let n=this.boundingSphere.center;if(an.setFromBufferAttribute(t),e)for(let r=0,o=e.length;r<o;r++){let a=e[r];Rs.setFromBufferAttribute(a),this.morphTargetsRelative?(Fe.addVectors(an.min,Rs.min),an.expandByPoint(Fe),Fe.addVectors(an.max,Rs.max),an.expandByPoint(Fe)):(an.expandByPoint(Rs.min),an.expandByPoint(Rs.max))}an.getCenter(n);let s=0;for(let r=0,o=t.count;r<o;r++)Fe.fromBufferAttribute(t,r),s=Math.max(s,n.distanceToSquared(Fe));if(e)for(let r=0,o=e.length;r<o;r++){let a=e[r],c=this.morphTargetsRelative;for(let l=0,u=a.count;l<u;l++)Fe.fromBufferAttribute(a,l),c&&(ts.fromBufferAttribute(t,l),Fe.add(ts)),s=Math.max(s,n.distanceToSquared(Fe))}this.boundingSphere.radius=Math.sqrt(s),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){let t=this.index,e=this.attributes;if(t===null||e.position===void 0||e.normal===void 0||e.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}let n=e.position,s=e.normal,r=e.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new tn(new Float32Array(4*n.count),4));let o=this.getAttribute("tangent"),a=[],c=[];for(let I=0;I<n.count;I++)a[I]=new H,c[I]=new H;let l=new H,u=new H,h=new H,d=new $t,p=new $t,g=new $t,x=new H,m=new H;function f(I,M,_){l.fromBufferAttribute(n,I),u.fromBufferAttribute(n,M),h.fromBufferAttribute(n,_),d.fromBufferAttribute(r,I),p.fromBufferAttribute(r,M),g.fromBufferAttribute(r,_),u.sub(l),h.sub(l),p.sub(d),g.sub(d);let E=1/(p.x*g.y-g.x*p.y);isFinite(E)&&(x.copy(u).multiplyScalar(g.y).addScaledVector(h,-p.y).multiplyScalar(E),m.copy(h).multiplyScalar(p.x).addScaledVector(u,-g.x).multiplyScalar(E),a[I].add(x),a[M].add(x),a[_].add(x),c[I].add(m),c[M].add(m),c[_].add(m))}let y=this.groups;y.length===0&&(y=[{start:0,count:t.count}]);for(let I=0,M=y.length;I<M;++I){let _=y[I],E=_.start,R=_.count;for(let U=E,F=E+R;U<F;U+=3)f(t.getX(U+0),t.getX(U+1),t.getX(U+2))}let b=new H,v=new H,S=new H,w=new H;function C(I){S.fromBufferAttribute(s,I),w.copy(S);let M=a[I];b.copy(M),b.sub(S.multiplyScalar(S.dot(M))).normalize(),v.crossVectors(w,M);let E=v.dot(c[I])<0?-1:1;o.setXYZW(I,b.x,b.y,b.z,E)}for(let I=0,M=y.length;I<M;++I){let _=y[I],E=_.start,R=_.count;for(let U=E,F=E+R;U<F;U+=3)C(t.getX(U+0)),C(t.getX(U+1)),C(t.getX(U+2))}}computeVertexNormals(){let t=this.index,e=this.getAttribute("position");if(e!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new tn(new Float32Array(e.count*3),3),this.setAttribute("normal",n);else for(let d=0,p=n.count;d<p;d++)n.setXYZ(d,0,0,0);let s=new H,r=new H,o=new H,a=new H,c=new H,l=new H,u=new H,h=new H;if(t)for(let d=0,p=t.count;d<p;d+=3){let g=t.getX(d+0),x=t.getX(d+1),m=t.getX(d+2);s.fromBufferAttribute(e,g),r.fromBufferAttribute(e,x),o.fromBufferAttribute(e,m),u.subVectors(o,r),h.subVectors(s,r),u.cross(h),a.fromBufferAttribute(n,g),c.fromBufferAttribute(n,x),l.fromBufferAttribute(n,m),a.add(u),c.add(u),l.add(u),n.setXYZ(g,a.x,a.y,a.z),n.setXYZ(x,c.x,c.y,c.z),n.setXYZ(m,l.x,l.y,l.z)}else for(let d=0,p=e.count;d<p;d+=3)s.fromBufferAttribute(e,d+0),r.fromBufferAttribute(e,d+1),o.fromBufferAttribute(e,d+2),u.subVectors(o,r),h.subVectors(s,r),u.cross(h),n.setXYZ(d+0,u.x,u.y,u.z),n.setXYZ(d+1,u.x,u.y,u.z),n.setXYZ(d+2,u.x,u.y,u.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){let t=this.attributes.normal;for(let e=0,n=t.count;e<n;e++)Fe.fromBufferAttribute(t,e),Fe.normalize(),t.setXYZ(e,Fe.x,Fe.y,Fe.z)}toNonIndexed(){function t(a,c){let l=a.array,u=a.itemSize,h=a.normalized,d=new l.constructor(c.length*u),p=0,g=0;for(let x=0,m=c.length;x<m;x++){a.isInterleavedBufferAttribute?p=c[x]*a.data.stride+a.offset:p=c[x]*u;for(let f=0;f<u;f++)d[g++]=l[p++]}return new tn(d,u,h)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;let e=new i,n=this.index.array,s=this.attributes;for(let a in s){let c=s[a],l=t(c,n);e.setAttribute(a,l)}let r=this.morphAttributes;for(let a in r){let c=[],l=r[a];for(let u=0,h=l.length;u<h;u++){let d=l[u],p=t(d,n);c.push(p)}e.morphAttributes[a]=c}e.morphTargetsRelative=this.morphTargetsRelative;let o=this.groups;for(let a=0,c=o.length;a<c;a++){let l=o[a];e.addGroup(l.start,l.count,l.materialIndex)}return e}toJSON(){let t={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(t.uuid=this.uuid,t.type=this.type,this.name!==""&&(t.name=this.name),Object.keys(this.userData).length>0&&(t.userData=this.userData),this.parameters!==void 0){let c=this.parameters;for(let l in c)c[l]!==void 0&&(t[l]=c[l]);return t}t.data={attributes:{}};let e=this.index;e!==null&&(t.data.index={type:e.array.constructor.name,array:Array.prototype.slice.call(e.array)});let n=this.attributes;for(let c in n){let l=n[c];t.data.attributes[c]=l.toJSON(t.data)}let s={},r=!1;for(let c in this.morphAttributes){let l=this.morphAttributes[c],u=[];for(let h=0,d=l.length;h<d;h++){let p=l[h];u.push(p.toJSON(t.data))}u.length>0&&(s[c]=u,r=!0)}r&&(t.data.morphAttributes=s,t.data.morphTargetsRelative=this.morphTargetsRelative);let o=this.groups;o.length>0&&(t.data.groups=JSON.parse(JSON.stringify(o)));let a=this.boundingSphere;return a!==null&&(t.data.boundingSphere=a.toJSON()),t}clone(){return new this.constructor().copy(this)}copy(t){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;let e={};this.name=t.name;let n=t.index;n!==null&&this.setIndex(n.clone());let s=t.attributes;for(let l in s){let u=s[l];this.setAttribute(l,u.clone(e))}let r=t.morphAttributes;for(let l in r){let u=[],h=r[l];for(let d=0,p=h.length;d<p;d++)u.push(h[d].clone(e));this.morphAttributes[l]=u}this.morphTargetsRelative=t.morphTargetsRelative;let o=t.groups;for(let l=0,u=o.length;l<u;l++){let h=o[l];this.addGroup(h.start,h.count,h.materialIndex)}let a=t.boundingBox;a!==null&&(this.boundingBox=a.clone());let c=t.boundingSphere;return c!==null&&(this.boundingSphere=c.clone()),this.drawRange.start=t.drawRange.start,this.drawRange.count=t.drawRange.count,this.userData=t.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}},Pl=new jt,Mi=new Os,Rr=new hn,Ll=new H,Ir=new H,Pr=new H,Lr=new H,Ja=new H,Dr=new H,Dl=new H,Ur=new H,Te=class extends we{constructor(t=new He,e=new zs){super(),this.isMesh=!0,this.type="Mesh",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),t.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=t.morphTargetInfluences.slice()),t.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},t.morphTargetDictionary)),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}updateMorphTargets(){let e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){let s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){let a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}getVertexPosition(t,e){let n=this.geometry,s=n.attributes.position,r=n.morphAttributes.position,o=n.morphTargetsRelative;e.fromBufferAttribute(s,t);let a=this.morphTargetInfluences;if(r&&a){Dr.set(0,0,0);for(let c=0,l=r.length;c<l;c++){let u=a[c],h=r[c];u!==0&&(Ja.fromBufferAttribute(h,t),o?Dr.addScaledVector(Ja,u):Dr.addScaledVector(Ja.sub(e),u))}e.add(Dr)}return e}raycast(t,e){let n=this.geometry,s=this.material,r=this.matrixWorld;s!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),Rr.copy(n.boundingSphere),Rr.applyMatrix4(r),Mi.copy(t.ray).recast(t.near),!(Rr.containsPoint(Mi.origin)===!1&&(Mi.intersectSphere(Rr,Ll)===null||Mi.origin.distanceToSquared(Ll)>(t.far-t.near)**2))&&(Pl.copy(r).invert(),Mi.copy(t.ray).applyMatrix4(Pl),!(n.boundingBox!==null&&Mi.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(t,e,Mi)))}_computeIntersections(t,e,n){let s,r=this.geometry,o=this.material,a=r.index,c=r.attributes.position,l=r.attributes.uv,u=r.attributes.uv1,h=r.attributes.normal,d=r.groups,p=r.drawRange;if(a!==null)if(Array.isArray(o))for(let g=0,x=d.length;g<x;g++){let m=d[g],f=o[m.materialIndex],y=Math.max(m.start,p.start),b=Math.min(a.count,Math.min(m.start+m.count,p.start+p.count));for(let v=y,S=b;v<S;v+=3){let w=a.getX(v),C=a.getX(v+1),I=a.getX(v+2);s=Fr(this,f,t,n,l,u,h,w,C,I),s&&(s.faceIndex=Math.floor(v/3),s.face.materialIndex=m.materialIndex,e.push(s))}}else{let g=Math.max(0,p.start),x=Math.min(a.count,p.start+p.count);for(let m=g,f=x;m<f;m+=3){let y=a.getX(m),b=a.getX(m+1),v=a.getX(m+2);s=Fr(this,o,t,n,l,u,h,y,b,v),s&&(s.faceIndex=Math.floor(m/3),e.push(s))}}else if(c!==void 0)if(Array.isArray(o))for(let g=0,x=d.length;g<x;g++){let m=d[g],f=o[m.materialIndex],y=Math.max(m.start,p.start),b=Math.min(c.count,Math.min(m.start+m.count,p.start+p.count));for(let v=y,S=b;v<S;v+=3){let w=v,C=v+1,I=v+2;s=Fr(this,f,t,n,l,u,h,w,C,I),s&&(s.faceIndex=Math.floor(v/3),s.face.materialIndex=m.materialIndex,e.push(s))}}else{let g=Math.max(0,p.start),x=Math.min(c.count,p.start+p.count);for(let m=g,f=x;m<f;m+=3){let y=m,b=m+1,v=m+2;s=Fr(this,o,t,n,l,u,h,y,b,v),s&&(s.faceIndex=Math.floor(m/3),e.push(s))}}}};function Cd(i,t,e,n,s,r,o,a){let c;if(t.side===Ke?c=n.intersectTriangle(o,r,s,!0,a):c=n.intersectTriangle(s,r,o,t.side===Vn,a),c===null)return null;Ur.copy(a),Ur.applyMatrix4(i.matrixWorld);let l=e.ray.origin.distanceTo(Ur);return l<e.near||l>e.far?null:{distance:l,point:Ur.clone(),object:i}}function Fr(i,t,e,n,s,r,o,a,c,l){i.getVertexPosition(a,Ir),i.getVertexPosition(c,Pr),i.getVertexPosition(l,Lr);let u=Cd(i,t,e,n,Ir,Pr,Lr,Dl);if(u){let h=new H;ni.getBarycoord(Dl,Ir,Pr,Lr,h),s&&(u.uv=ni.getInterpolatedAttribute(s,a,c,l,h,new $t)),r&&(u.uv1=ni.getInterpolatedAttribute(r,a,c,l,h,new $t)),o&&(u.normal=ni.getInterpolatedAttribute(o,a,c,l,h,new H),u.normal.dot(n.direction)>0&&u.normal.multiplyScalar(-1));let d={a,b:c,c:l,normal:new H,materialIndex:0};ni.getNormal(Ir,Pr,Lr,d.normal),u.face=d,u.barycoord=h}return u}var cs=class i extends He{constructor(t=1,e=1,n=1,s=1,r=1,o=1){super(),this.type="BoxGeometry",this.parameters={width:t,height:e,depth:n,widthSegments:s,heightSegments:r,depthSegments:o};let a=this;s=Math.floor(s),r=Math.floor(r),o=Math.floor(o);let c=[],l=[],u=[],h=[],d=0,p=0;g("z","y","x",-1,-1,n,e,t,o,r,0),g("z","y","x",1,-1,n,e,-t,o,r,1),g("x","z","y",1,1,t,n,e,s,o,2),g("x","z","y",1,-1,t,n,-e,s,o,3),g("x","y","z",1,-1,t,e,n,s,r,4),g("x","y","z",-1,-1,t,e,-n,s,r,5),this.setIndex(c),this.setAttribute("position",new ce(l,3)),this.setAttribute("normal",new ce(u,3)),this.setAttribute("uv",new ce(h,2));function g(x,m,f,y,b,v,S,w,C,I,M){let _=v/C,E=S/I,R=v/2,U=S/2,F=w/2,O=C+1,L=I+1,z=0,N=0,Y=new H;for(let j=0;j<L;j++){let Z=j*E-U;for(let lt=0;lt<O;lt++){let At=lt*_-R;Y[x]=At*y,Y[m]=Z*b,Y[f]=F,l.push(Y.x,Y.y,Y.z),Y[x]=0,Y[m]=0,Y[f]=w>0?1:-1,u.push(Y.x,Y.y,Y.z),h.push(lt/C),h.push(1-j/I),z+=1}}for(let j=0;j<I;j++)for(let Z=0;Z<C;Z++){let lt=d+Z+O*j,At=d+Z+O*(j+1),Ot=d+(Z+1)+O*(j+1),St=d+(Z+1)+O*j;c.push(lt,At,St),c.push(At,Ot,St),N+=6}a.addGroup(p,N,M),p+=N,d+=z}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new i(t.width,t.height,t.depth,t.widthSegments,t.heightSegments,t.depthSegments)}};function Di(i){let t={};for(let e in i){t[e]={};for(let n in i[e]){let s=i[e][n];s&&(s.isColor||s.isMatrix3||s.isMatrix4||s.isVector2||s.isVector3||s.isVector4||s.isTexture||s.isQuaternion)?s.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),t[e][n]=null):t[e][n]=s.clone():Array.isArray(s)?t[e][n]=s.slice():t[e][n]=s}}return t}function Ge(i){let t={};for(let e=0;e<i.length;e++){let n=Di(i[e]);for(let s in n)t[s]=n[s]}return t}function Rd(i){let t=[];for(let e=0;e<i.length;e++)t.push(i[e].clone());return t}function wc(i){let t=i.getRenderTarget();return t===null?i.outputColorSpace:t.isXRRenderTarget===!0?t.texture.colorSpace:Qt.workingColorSpace}var Ph={clone:Di,merge:Ge},Id=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,Pd=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`,Jt=class extends ri{constructor(t){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=Id,this.fragmentShader=Pd,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,t!==void 0&&this.setValues(t)}copy(t){return super.copy(t),this.fragmentShader=t.fragmentShader,this.vertexShader=t.vertexShader,this.uniforms=Di(t.uniforms),this.uniformsGroups=Rd(t.uniformsGroups),this.defines=Object.assign({},t.defines),this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.fog=t.fog,this.lights=t.lights,this.clipping=t.clipping,this.extensions=Object.assign({},t.extensions),this.glslVersion=t.glslVersion,this}toJSON(t){let e=super.toJSON(t);e.glslVersion=this.glslVersion,e.uniforms={};for(let s in this.uniforms){let o=this.uniforms[s].value;o&&o.isTexture?e.uniforms[s]={type:"t",value:o.toJSON(t).uuid}:o&&o.isColor?e.uniforms[s]={type:"c",value:o.getHex()}:o&&o.isVector2?e.uniforms[s]={type:"v2",value:o.toArray()}:o&&o.isVector3?e.uniforms[s]={type:"v3",value:o.toArray()}:o&&o.isVector4?e.uniforms[s]={type:"v4",value:o.toArray()}:o&&o.isMatrix3?e.uniforms[s]={type:"m3",value:o.toArray()}:o&&o.isMatrix4?e.uniforms[s]={type:"m4",value:o.toArray()}:e.uniforms[s]={value:o}}Object.keys(this.defines).length>0&&(e.defines=this.defines),e.vertexShader=this.vertexShader,e.fragmentShader=this.fragmentShader,e.lights=this.lights,e.clipping=this.clipping;let n={};for(let s in this.extensions)this.extensions[s]===!0&&(n[s]=!0);return Object.keys(n).length>0&&(e.extensions=n),e}},Hs=class extends we{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new jt,this.projectionMatrix=new jt,this.projectionMatrixInverse=new jt,this.coordinateSystem=Mn,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(t,e){return super.copy(t,e),this.matrixWorldInverse.copy(t.matrixWorldInverse),this.projectionMatrix.copy(t.projectionMatrix),this.projectionMatrixInverse.copy(t.projectionMatrixInverse),this.coordinateSystem=t.coordinateSystem,this}getWorldDirection(t){return super.getWorldDirection(t).negate()}updateMatrixWorld(t){super.updateMatrixWorld(t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(t,e){super.updateWorldMatrix(t,e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}},ei=new H,Ul=new $t,Fl=new $t,ke=class extends Hs{constructor(t=50,e=1,n=.1,s=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=t,this.zoom=1,this.near=n,this.far=s,this.focus=10,this.aspect=e,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.fov=t.fov,this.zoom=t.zoom,this.near=t.near,this.far=t.far,this.focus=t.focus,this.aspect=t.aspect,this.view=t.view===null?null:Object.assign({},t.view),this.filmGauge=t.filmGauge,this.filmOffset=t.filmOffset,this}setFocalLength(t){let e=.5*this.getFilmHeight()/t;this.fov=Zr*2*Math.atan(e),this.updateProjectionMatrix()}getFocalLength(){let t=Math.tan(Ra*.5*this.fov);return .5*this.getFilmHeight()/t}getEffectiveFOV(){return Zr*2*Math.atan(Math.tan(Ra*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(t,e,n){ei.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),e.set(ei.x,ei.y).multiplyScalar(-t/ei.z),ei.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(ei.x,ei.y).multiplyScalar(-t/ei.z)}getViewSize(t,e){return this.getViewBounds(t,Ul,Fl),e.subVectors(Fl,Ul)}setViewOffset(t,e,n,s,r,o){this.aspect=t/e,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let t=this.near,e=t*Math.tan(Ra*.5*this.fov)/this.zoom,n=2*e,s=this.aspect*n,r=-.5*s,o=this.view;if(this.view!==null&&this.view.enabled){let c=o.fullWidth,l=o.fullHeight;r+=o.offsetX*s/c,e-=o.offsetY*n/l,s*=o.width/c,n*=o.height/l}let a=this.filmOffset;a!==0&&(r+=t*a/this.getFilmWidth()),this.projectionMatrix.makePerspective(r,r+s,e,e-n,t,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){let e=super.toJSON(t);return e.object.fov=this.fov,e.object.zoom=this.zoom,e.object.near=this.near,e.object.far=this.far,e.object.focus=this.focus,e.object.aspect=this.aspect,this.view!==null&&(e.object.view=Object.assign({},this.view)),e.object.filmGauge=this.filmGauge,e.object.filmOffset=this.filmOffset,e}},es=-90,ns=1,jr=class extends we{constructor(t,e,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;let s=new ke(es,ns,t,e);s.layers=this.layers,this.add(s);let r=new ke(es,ns,t,e);r.layers=this.layers,this.add(r);let o=new ke(es,ns,t,e);o.layers=this.layers,this.add(o);let a=new ke(es,ns,t,e);a.layers=this.layers,this.add(a);let c=new ke(es,ns,t,e);c.layers=this.layers,this.add(c);let l=new ke(es,ns,t,e);l.layers=this.layers,this.add(l)}updateCoordinateSystem(){let t=this.coordinateSystem,e=this.children.concat(),[n,s,r,o,a,c]=e;for(let l of e)this.remove(l);if(t===Mn)n.up.set(0,1,0),n.lookAt(1,0,0),s.up.set(0,1,0),s.lookAt(-1,0,0),r.up.set(0,0,-1),r.lookAt(0,1,0),o.up.set(0,0,1),o.lookAt(0,-1,0),a.up.set(0,1,0),a.lookAt(0,0,1),c.up.set(0,1,0),c.lookAt(0,0,-1);else if(t===Us)n.up.set(0,-1,0),n.lookAt(-1,0,0),s.up.set(0,-1,0),s.lookAt(1,0,0),r.up.set(0,0,1),r.lookAt(0,1,0),o.up.set(0,0,-1),o.lookAt(0,-1,0),a.up.set(0,-1,0),a.lookAt(0,0,1),c.up.set(0,-1,0),c.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+t);for(let l of e)this.add(l),l.updateMatrixWorld()}update(t,e){this.parent===null&&this.updateMatrixWorld();let{renderTarget:n,activeMipmapLevel:s}=this;this.coordinateSystem!==t.coordinateSystem&&(this.coordinateSystem=t.coordinateSystem,this.updateCoordinateSystem());let[r,o,a,c,l,u]=this.children,h=t.getRenderTarget(),d=t.getActiveCubeFace(),p=t.getActiveMipmapLevel(),g=t.xr.enabled;t.xr.enabled=!1;let x=n.texture.generateMipmaps;n.texture.generateMipmaps=!1,t.setRenderTarget(n,0,s),t.render(e,r),t.setRenderTarget(n,1,s),t.render(e,o),t.setRenderTarget(n,2,s),t.render(e,a),t.setRenderTarget(n,3,s),t.render(e,c),t.setRenderTarget(n,4,s),t.render(e,l),n.texture.generateMipmaps=x,t.setRenderTarget(n,5,s),t.render(e,u),t.setRenderTarget(h,d,p),t.xr.enabled=g,n.texture.needsPMREMUpdate=!0}},Gs=class extends $e{constructor(t=[],e=Pi,n,s,r,o,a,c,l,u){super(t,e,n,s,r,o,a,c,l,u),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(t){this.image=t}},Qr=class extends En{constructor(t=1,e={}){super(t,t,e),this.isWebGLCubeRenderTarget=!0;let n={width:t,height:t,depth:1},s=[n,n,n,n,n,n];this.texture=new Gs(s),this._setTextureOptions(e),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(t,e){this.texture.type=e.type,this.texture.colorSpace=e.colorSpace,this.texture.generateMipmaps=e.generateMipmaps,this.texture.minFilter=e.minFilter,this.texture.magFilter=e.magFilter;let n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},s=new cs(5,5,5),r=new Jt({name:"CubemapFromEquirect",uniforms:Di(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:Ke,blending:Wn});r.uniforms.tEquirect.value=e;let o=new Te(s,r),a=e.minFilter;return e.minFilter===li&&(e.minFilter=Ze),new jr(1,10,this).update(t,o),e.minFilter=a,o.geometry.dispose(),o.material.dispose(),this}clear(t,e=!0,n=!0,s=!0){let r=t.getRenderTarget();for(let o=0;o<6;o++)t.setRenderTarget(this,o),t.clear(e,n,s);t.setRenderTarget(r)}},zn=class extends we{constructor(){super(),this.isGroup=!0,this.type="Group"}},Ld={type:"move"},ls=class{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new zn,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new zn,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new H,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new H),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new zn,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new H,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new H),this._grip}dispatchEvent(t){return this._targetRay!==null&&this._targetRay.dispatchEvent(t),this._grip!==null&&this._grip.dispatchEvent(t),this._hand!==null&&this._hand.dispatchEvent(t),this}connect(t){if(t&&t.hand){let e=this._hand;if(e)for(let n of t.hand.values())this._getHandJoint(e,n)}return this.dispatchEvent({type:"connected",data:t}),this}disconnect(t){return this.dispatchEvent({type:"disconnected",data:t}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(t,e,n){let s=null,r=null,o=null,a=this._targetRay,c=this._grip,l=this._hand;if(t&&e.session.visibilityState!=="visible-blurred"){if(l&&t.hand){o=!0;for(let x of t.hand.values()){let m=e.getJointPose(x,n),f=this._getHandJoint(l,x);m!==null&&(f.matrix.fromArray(m.transform.matrix),f.matrix.decompose(f.position,f.rotation,f.scale),f.matrixWorldNeedsUpdate=!0,f.jointRadius=m.radius),f.visible=m!==null}let u=l.joints["index-finger-tip"],h=l.joints["thumb-tip"],d=u.position.distanceTo(h.position),p=.02,g=.005;l.inputState.pinching&&d>p+g?(l.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:t.handedness,target:this})):!l.inputState.pinching&&d<=p-g&&(l.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:t.handedness,target:this}))}else c!==null&&t.gripSpace&&(r=e.getPose(t.gripSpace,n),r!==null&&(c.matrix.fromArray(r.transform.matrix),c.matrix.decompose(c.position,c.rotation,c.scale),c.matrixWorldNeedsUpdate=!0,r.linearVelocity?(c.hasLinearVelocity=!0,c.linearVelocity.copy(r.linearVelocity)):c.hasLinearVelocity=!1,r.angularVelocity?(c.hasAngularVelocity=!0,c.angularVelocity.copy(r.angularVelocity)):c.hasAngularVelocity=!1));a!==null&&(s=e.getPose(t.targetRaySpace,n),s===null&&r!==null&&(s=r),s!==null&&(a.matrix.fromArray(s.transform.matrix),a.matrix.decompose(a.position,a.rotation,a.scale),a.matrixWorldNeedsUpdate=!0,s.linearVelocity?(a.hasLinearVelocity=!0,a.linearVelocity.copy(s.linearVelocity)):a.hasLinearVelocity=!1,s.angularVelocity?(a.hasAngularVelocity=!0,a.angularVelocity.copy(s.angularVelocity)):a.hasAngularVelocity=!1,this.dispatchEvent(Ld)))}return a!==null&&(a.visible=s!==null),c!==null&&(c.visible=r!==null),l!==null&&(l.visible=o!==null),this}_getHandJoint(t,e){if(t.joints[e.jointName]===void 0){let n=new zn;n.matrixAutoUpdate=!1,n.visible=!1,t.joints[e.jointName]=n,t.add(n)}return t.joints[e.jointName]}};var Ws=class extends we{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new Cn,this.environmentIntensity=1,this.environmentRotation=new Cn,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(t,e){return super.copy(t,e),t.background!==null&&(this.background=t.background.clone()),t.environment!==null&&(this.environment=t.environment.clone()),t.fog!==null&&(this.fog=t.fog.clone()),this.backgroundBlurriness=t.backgroundBlurriness,this.backgroundIntensity=t.backgroundIntensity,this.backgroundRotation.copy(t.backgroundRotation),this.environmentIntensity=t.environmentIntensity,this.environmentRotation.copy(t.environmentRotation),t.overrideMaterial!==null&&(this.overrideMaterial=t.overrideMaterial.clone()),this.matrixAutoUpdate=t.matrixAutoUpdate,this}toJSON(t){let e=super.toJSON(t);return this.fog!==null&&(e.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(e.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(e.object.backgroundIntensity=this.backgroundIntensity),e.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(e.object.environmentIntensity=this.environmentIntensity),e.object.environmentRotation=this.environmentRotation.toArray(),e}};var hs=class extends $e{constructor(t=null,e=1,n=1,s,r,o,a,c,l=Ve,u=Ve,h,d){super(null,o,a,c,l,u,s,r,h,d),this.isDataTexture=!0,this.image={data:t,width:e,height:n},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};var Ai=class extends tn{constructor(t,e,n,s=1){super(t,e,n),this.isInstancedBufferAttribute=!0,this.meshPerAttribute=s}copy(t){return super.copy(t),this.meshPerAttribute=t.meshPerAttribute,this}toJSON(){let t=super.toJSON();return t.meshPerAttribute=this.meshPerAttribute,t.isInstancedBufferAttribute=!0,t}},is=new jt,Nl=new jt,Nr=[],Ol=new An,Dd=new jt,Is=new Te,Ps=new hn,Je=class extends Te{constructor(t,e,n){super(t,e),this.isInstancedMesh=!0,this.instanceMatrix=new Ai(new Float32Array(n*16),16),this.instanceColor=null,this.morphTexture=null,this.count=n,this.boundingBox=null,this.boundingSphere=null;for(let s=0;s<n;s++)this.setMatrixAt(s,Dd)}computeBoundingBox(){let t=this.geometry,e=this.count;this.boundingBox===null&&(this.boundingBox=new An),t.boundingBox===null&&t.computeBoundingBox(),this.boundingBox.makeEmpty();for(let n=0;n<e;n++)this.getMatrixAt(n,is),Ol.copy(t.boundingBox).applyMatrix4(is),this.boundingBox.union(Ol)}computeBoundingSphere(){let t=this.geometry,e=this.count;this.boundingSphere===null&&(this.boundingSphere=new hn),t.boundingSphere===null&&t.computeBoundingSphere(),this.boundingSphere.makeEmpty();for(let n=0;n<e;n++)this.getMatrixAt(n,is),Ps.copy(t.boundingSphere).applyMatrix4(is),this.boundingSphere.union(Ps)}copy(t,e){return super.copy(t,e),this.instanceMatrix.copy(t.instanceMatrix),t.morphTexture!==null&&(this.morphTexture=t.morphTexture.clone()),t.instanceColor!==null&&(this.instanceColor=t.instanceColor.clone()),this.count=t.count,t.boundingBox!==null&&(this.boundingBox=t.boundingBox.clone()),t.boundingSphere!==null&&(this.boundingSphere=t.boundingSphere.clone()),this}getColorAt(t,e){e.fromArray(this.instanceColor.array,t*3)}getMatrixAt(t,e){e.fromArray(this.instanceMatrix.array,t*16)}getMorphAt(t,e){let n=e.morphTargetInfluences,s=this.morphTexture.source.data.data,r=n.length+1,o=t*r+1;for(let a=0;a<n.length;a++)n[a]=s[o+a]}raycast(t,e){let n=this.matrixWorld,s=this.count;if(Is.geometry=this.geometry,Is.material=this.material,Is.material!==void 0&&(this.boundingSphere===null&&this.computeBoundingSphere(),Ps.copy(this.boundingSphere),Ps.applyMatrix4(n),t.ray.intersectsSphere(Ps)!==!1))for(let r=0;r<s;r++){this.getMatrixAt(r,is),Nl.multiplyMatrices(n,is),Is.matrixWorld=Nl,Is.raycast(t,Nr);for(let o=0,a=Nr.length;o<a;o++){let c=Nr[o];c.instanceId=r,c.object=this,e.push(c)}Nr.length=0}}setColorAt(t,e){this.instanceColor===null&&(this.instanceColor=new Ai(new Float32Array(this.instanceMatrix.count*3).fill(1),3)),e.toArray(this.instanceColor.array,t*3)}setMatrixAt(t,e){e.toArray(this.instanceMatrix.array,t*16)}setMorphAt(t,e){let n=e.morphTargetInfluences,s=n.length+1;this.morphTexture===null&&(this.morphTexture=new hs(new Float32Array(s*this.count),s,this.count,Io,bn));let r=this.morphTexture.source.data.data,o=0;for(let l=0;l<n.length;l++)o+=n[l];let a=this.geometry.morphTargetsRelative?1:1-o,c=s*t;r[c]=a,r.set(n,c+1)}updateMorphTargets(){}dispose(){this.dispatchEvent({type:"dispose"}),this.morphTexture!==null&&(this.morphTexture.dispose(),this.morphTexture=null)}},Ka=new H,Ud=new H,Fd=new Gt,Tn=class{constructor(t=new H(1,0,0),e=0){this.isPlane=!0,this.normal=t,this.constant=e}set(t,e){return this.normal.copy(t),this.constant=e,this}setComponents(t,e,n,s){return this.normal.set(t,e,n),this.constant=s,this}setFromNormalAndCoplanarPoint(t,e){return this.normal.copy(t),this.constant=-e.dot(this.normal),this}setFromCoplanarPoints(t,e,n){let s=Ka.subVectors(n,e).cross(Ud.subVectors(t,e)).normalize();return this.setFromNormalAndCoplanarPoint(s,t),this}copy(t){return this.normal.copy(t.normal),this.constant=t.constant,this}normalize(){let t=1/this.normal.length();return this.normal.multiplyScalar(t),this.constant*=t,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(t){return this.normal.dot(t)+this.constant}distanceToSphere(t){return this.distanceToPoint(t.center)-t.radius}projectPoint(t,e){return e.copy(t).addScaledVector(this.normal,-this.distanceToPoint(t))}intersectLine(t,e){let n=t.delta(Ka),s=this.normal.dot(n);if(s===0)return this.distanceToPoint(t.start)===0?e.copy(t.start):null;let r=-(t.start.dot(this.normal)+this.constant)/s;return r<0||r>1?null:e.copy(t.start).addScaledVector(n,r)}intersectsLine(t){let e=this.distanceToPoint(t.start),n=this.distanceToPoint(t.end);return e<0&&n>0||n<0&&e>0}intersectsBox(t){return t.intersectsPlane(this)}intersectsSphere(t){return t.intersectsPlane(this)}coplanarPoint(t){return t.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(t,e){let n=e||Fd.getNormalMatrix(t),s=this.coplanarPoint(Ka).applyMatrix4(t),r=this.normal.applyMatrix3(n).normalize();return this.constant=-s.dot(r),this}translate(t){return this.constant-=t.dot(this.normal),this}equals(t){return t.normal.equals(this.normal)&&t.constant===this.constant}clone(){return new this.constructor().copy(this)}},bi=new hn,Nd=new $t(.5,.5),Or=new H,Ci=class{constructor(t=new Tn,e=new Tn,n=new Tn,s=new Tn,r=new Tn,o=new Tn){this.planes=[t,e,n,s,r,o]}set(t,e,n,s,r,o){let a=this.planes;return a[0].copy(t),a[1].copy(e),a[2].copy(n),a[3].copy(s),a[4].copy(r),a[5].copy(o),this}copy(t){let e=this.planes;for(let n=0;n<6;n++)e[n].copy(t.planes[n]);return this}setFromProjectionMatrix(t,e=Mn,n=!1){let s=this.planes,r=t.elements,o=r[0],a=r[1],c=r[2],l=r[3],u=r[4],h=r[5],d=r[6],p=r[7],g=r[8],x=r[9],m=r[10],f=r[11],y=r[12],b=r[13],v=r[14],S=r[15];if(s[0].setComponents(l-o,p-u,f-g,S-y).normalize(),s[1].setComponents(l+o,p+u,f+g,S+y).normalize(),s[2].setComponents(l+a,p+h,f+x,S+b).normalize(),s[3].setComponents(l-a,p-h,f-x,S-b).normalize(),n)s[4].setComponents(c,d,m,v).normalize(),s[5].setComponents(l-c,p-d,f-m,S-v).normalize();else if(s[4].setComponents(l-c,p-d,f-m,S-v).normalize(),e===Mn)s[5].setComponents(l+c,p+d,f+m,S+v).normalize();else if(e===Us)s[5].setComponents(c,d,m,v).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+e);return this}intersectsObject(t){if(t.boundingSphere!==void 0)t.boundingSphere===null&&t.computeBoundingSphere(),bi.copy(t.boundingSphere).applyMatrix4(t.matrixWorld);else{let e=t.geometry;e.boundingSphere===null&&e.computeBoundingSphere(),bi.copy(e.boundingSphere).applyMatrix4(t.matrixWorld)}return this.intersectsSphere(bi)}intersectsSprite(t){bi.center.set(0,0,0);let e=Nd.distanceTo(t.center);return bi.radius=.7071067811865476+e,bi.applyMatrix4(t.matrixWorld),this.intersectsSphere(bi)}intersectsSphere(t){let e=this.planes,n=t.center,s=-t.radius;for(let r=0;r<6;r++)if(e[r].distanceToPoint(n)<s)return!1;return!0}intersectsBox(t){let e=this.planes;for(let n=0;n<6;n++){let s=e[n];if(Or.x=s.normal.x>0?t.max.x:t.min.x,Or.y=s.normal.y>0?t.max.y:t.min.y,Or.z=s.normal.z>0?t.max.z:t.min.z,s.distanceToPoint(Or)<0)return!1}return!0}containsPoint(t){let e=this.planes;for(let n=0;n<6;n++)if(e[n].distanceToPoint(t)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}};var to=class extends ri{constructor(t){super(),this.isPointsMaterial=!0,this.type="PointsMaterial",this.color=new Yt(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.alphaMap=t.alphaMap,this.size=t.size,this.sizeAttenuation=t.sizeAttenuation,this.fog=t.fog,this}},Bl=new jt,oc=new Os,Br=new hn,zr=new H,Xs=class extends we{constructor(t=new He,e=new to){super(),this.isPoints=!0,this.type="Points",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}raycast(t,e){let n=this.geometry,s=this.matrixWorld,r=t.params.Points.threshold,o=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),Br.copy(n.boundingSphere),Br.applyMatrix4(s),Br.radius+=r,t.ray.intersectsSphere(Br)===!1)return;Bl.copy(s).invert(),oc.copy(t.ray).applyMatrix4(Bl);let a=r/((this.scale.x+this.scale.y+this.scale.z)/3),c=a*a,l=n.index,h=n.attributes.position;if(l!==null){let d=Math.max(0,o.start),p=Math.min(l.count,o.start+o.count);for(let g=d,x=p;g<x;g++){let m=l.getX(g);zr.fromBufferAttribute(h,m),zl(zr,m,c,s,t,e,this)}}else{let d=Math.max(0,o.start),p=Math.min(h.count,o.start+o.count);for(let g=d,x=p;g<x;g++)zr.fromBufferAttribute(h,g),zl(zr,g,c,s,t,e,this)}}updateMorphTargets(){let e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){let s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){let a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}};function zl(i,t,e,n,s,r,o){let a=oc.distanceSqToPoint(i);if(a<e){let c=new H;oc.closestPointToPoint(i,c),c.applyMatrix4(n);let l=s.ray.origin.distanceTo(c);if(l<s.near||l>s.far)return;r.push({distance:l,distanceToRay:Math.sqrt(a),point:c,index:t,face:null,faceIndex:null,barycoord:null,object:o})}}var qs=class extends $e{constructor(t,e){super({width:t,height:e}),this.isFramebufferTexture=!0,this.magFilter=Ve,this.minFilter=Ve,this.generateMipmaps=!1,this.needsUpdate=!0}};var Ys=class extends $e{constructor(t,e,n=hi,s,r,o,a=Ve,c=Ve,l,u=rs,h=1){if(u!==rs&&u!==ps)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");let d={width:t,height:e,depth:h};super(d,s,r,o,a,c,u,n,l),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(t){return super.copy(t),this.source=new as(Object.assign({},t.image)),this.compareFunction=t.compareFunction,this}toJSON(t){let e=super.toJSON(t);return this.compareFunction!==null&&(e.compareFunction=this.compareFunction),e}},Zs=class extends $e{constructor(t=null){super(),this.sourceTexture=t,this.isExternalTexture=!0}copy(t){return super.copy(t),this.sourceTexture=t.sourceTexture,this}};var eo=class i extends He{constructor(t=[],e=[],n=1,s=0){super(),this.type="PolyhedronGeometry",this.parameters={vertices:t,indices:e,radius:n,detail:s};let r=[],o=[];a(s),l(n),u(),this.setAttribute("position",new ce(r,3)),this.setAttribute("normal",new ce(r.slice(),3)),this.setAttribute("uv",new ce(o,2)),s===0?this.computeVertexNormals():this.normalizeNormals();function a(y){let b=new H,v=new H,S=new H;for(let w=0;w<e.length;w+=3)p(e[w+0],b),p(e[w+1],v),p(e[w+2],S),c(b,v,S,y)}function c(y,b,v,S){let w=S+1,C=[];for(let I=0;I<=w;I++){C[I]=[];let M=y.clone().lerp(v,I/w),_=b.clone().lerp(v,I/w),E=w-I;for(let R=0;R<=E;R++)R===0&&I===w?C[I][R]=M:C[I][R]=M.clone().lerp(_,R/E)}for(let I=0;I<w;I++)for(let M=0;M<2*(w-I)-1;M++){let _=Math.floor(M/2);M%2===0?(d(C[I][_+1]),d(C[I+1][_]),d(C[I][_])):(d(C[I][_+1]),d(C[I+1][_+1]),d(C[I+1][_]))}}function l(y){let b=new H;for(let v=0;v<r.length;v+=3)b.x=r[v+0],b.y=r[v+1],b.z=r[v+2],b.normalize().multiplyScalar(y),r[v+0]=b.x,r[v+1]=b.y,r[v+2]=b.z}function u(){let y=new H;for(let b=0;b<r.length;b+=3){y.x=r[b+0],y.y=r[b+1],y.z=r[b+2];let v=m(y)/2/Math.PI+.5,S=f(y)/Math.PI+.5;o.push(v,1-S)}g(),h()}function h(){for(let y=0;y<o.length;y+=6){let b=o[y+0],v=o[y+2],S=o[y+4],w=Math.max(b,v,S),C=Math.min(b,v,S);w>.9&&C<.1&&(b<.2&&(o[y+0]+=1),v<.2&&(o[y+2]+=1),S<.2&&(o[y+4]+=1))}}function d(y){r.push(y.x,y.y,y.z)}function p(y,b){let v=y*3;b.x=t[v+0],b.y=t[v+1],b.z=t[v+2]}function g(){let y=new H,b=new H,v=new H,S=new H,w=new $t,C=new $t,I=new $t;for(let M=0,_=0;M<r.length;M+=9,_+=6){y.set(r[M+0],r[M+1],r[M+2]),b.set(r[M+3],r[M+4],r[M+5]),v.set(r[M+6],r[M+7],r[M+8]),w.set(o[_+0],o[_+1]),C.set(o[_+2],o[_+3]),I.set(o[_+4],o[_+5]),S.copy(y).add(b).add(v).divideScalar(3);let E=m(S);x(w,_+0,y,E),x(C,_+2,b,E),x(I,_+4,v,E)}}function x(y,b,v,S){S<0&&y.x===1&&(o[b]=y.x-1),v.x===0&&v.z===0&&(o[b]=S/2/Math.PI+.5)}function m(y){return Math.atan2(y.z,-y.x)}function f(y){return Math.atan2(-y.y,Math.sqrt(y.x*y.x+y.z*y.z))}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new i(t.vertices,t.indices,t.radius,t.details)}};var no=class{constructor(){this.type="Curve",this.arcLengthDivisions=200,this.needsUpdate=!1,this.cacheArcLengths=null}getPoint(){console.warn("THREE.Curve: .getPoint() not implemented.")}getPointAt(t,e){let n=this.getUtoTmapping(t);return this.getPoint(n,e)}getPoints(t=5){let e=[];for(let n=0;n<=t;n++)e.push(this.getPoint(n/t));return e}getSpacedPoints(t=5){let e=[];for(let n=0;n<=t;n++)e.push(this.getPointAt(n/t));return e}getLength(){let t=this.getLengths();return t[t.length-1]}getLengths(t=this.arcLengthDivisions){if(this.cacheArcLengths&&this.cacheArcLengths.length===t+1&&!this.needsUpdate)return this.cacheArcLengths;this.needsUpdate=!1;let e=[],n,s=this.getPoint(0),r=0;e.push(0);for(let o=1;o<=t;o++)n=this.getPoint(o/t),r+=n.distanceTo(s),e.push(r),s=n;return this.cacheArcLengths=e,e}updateArcLengths(){this.needsUpdate=!0,this.getLengths()}getUtoTmapping(t,e=null){let n=this.getLengths(),s=0,r=n.length,o;e?o=e:o=t*n[r-1];let a=0,c=r-1,l;for(;a<=c;)if(s=Math.floor(a+(c-a)/2),l=n[s]-o,l<0)a=s+1;else if(l>0)c=s-1;else{c=s;break}if(s=c,n[s]===o)return s/(r-1);let u=n[s],d=n[s+1]-u,p=(o-u)/d;return(s+p)/(r-1)}getTangent(t,e){let s=t-1e-4,r=t+1e-4;s<0&&(s=0),r>1&&(r=1);let o=this.getPoint(s),a=this.getPoint(r),c=e||(o.isVector2?new $t:new H);return c.copy(a).sub(o).normalize(),c}getTangentAt(t,e){let n=this.getUtoTmapping(t);return this.getTangent(n,e)}computeFrenetFrames(t,e=!1){let n=new H,s=[],r=[],o=[],a=new H,c=new jt;for(let p=0;p<=t;p++){let g=p/t;s[p]=this.getTangentAt(g,new H)}r[0]=new H,o[0]=new H;let l=Number.MAX_VALUE,u=Math.abs(s[0].x),h=Math.abs(s[0].y),d=Math.abs(s[0].z);u<=l&&(l=u,n.set(1,0,0)),h<=l&&(l=h,n.set(0,1,0)),d<=l&&n.set(0,0,1),a.crossVectors(s[0],n).normalize(),r[0].crossVectors(s[0],a),o[0].crossVectors(s[0],r[0]);for(let p=1;p<=t;p++){if(r[p]=r[p-1].clone(),o[p]=o[p-1].clone(),a.crossVectors(s[p-1],s[p]),a.length()>Number.EPSILON){a.normalize();let g=Math.acos(Zt(s[p-1].dot(s[p]),-1,1));r[p].applyMatrix4(c.makeRotationAxis(a,g))}o[p].crossVectors(s[p],r[p])}if(e===!0){let p=Math.acos(Zt(r[0].dot(r[t]),-1,1));p/=t,s[0].dot(a.crossVectors(r[0],r[t]))>0&&(p=-p);for(let g=1;g<=t;g++)r[g].applyMatrix4(c.makeRotationAxis(s[g],p*g)),o[g].crossVectors(s[g],r[g])}return{tangents:s,normals:r,binormals:o}}clone(){return new this.constructor().copy(this)}copy(t){return this.arcLengthDivisions=t.arcLengthDivisions,this}toJSON(){let t={metadata:{version:4.7,type:"Curve",generator:"Curve.toJSON"}};return t.arcLengthDivisions=this.arcLengthDivisions,t.type=this.type,t}fromJSON(t){return this.arcLengthDivisions=t.arcLengthDivisions,this}};function Tc(){let i=0,t=0,e=0,n=0;function s(r,o,a,c){i=r,t=a,e=-3*r+3*o-2*a-c,n=2*r-2*o+a+c}return{initCatmullRom:function(r,o,a,c,l){s(o,a,l*(a-r),l*(c-o))},initNonuniformCatmullRom:function(r,o,a,c,l,u,h){let d=(o-r)/l-(a-r)/(l+u)+(a-o)/u,p=(a-o)/u-(c-o)/(u+h)+(c-a)/h;d*=u,p*=u,s(o,a,d,p)},calc:function(r){let o=r*r,a=o*r;return i+t*r+e*o+n*a}}}var kr=new H,ja=new Tc,Qa=new Tc,tc=new Tc,Ri=class extends no{constructor(t=[],e=!1,n="centripetal",s=.5){super(),this.isCatmullRomCurve3=!0,this.type="CatmullRomCurve3",this.points=t,this.closed=e,this.curveType=n,this.tension=s}getPoint(t,e=new H){let n=e,s=this.points,r=s.length,o=(r-(this.closed?0:1))*t,a=Math.floor(o),c=o-a;this.closed?a+=a>0?0:(Math.floor(Math.abs(a)/r)+1)*r:c===0&&a===r-1&&(a=r-2,c=1);let l,u;this.closed||a>0?l=s[(a-1)%r]:(kr.subVectors(s[0],s[1]).add(s[0]),l=kr);let h=s[a%r],d=s[(a+1)%r];if(this.closed||a+2<r?u=s[(a+2)%r]:(kr.subVectors(s[r-1],s[r-2]).add(s[r-1]),u=kr),this.curveType==="centripetal"||this.curveType==="chordal"){let p=this.curveType==="chordal"?.5:.25,g=Math.pow(l.distanceToSquared(h),p),x=Math.pow(h.distanceToSquared(d),p),m=Math.pow(d.distanceToSquared(u),p);x<1e-4&&(x=1),g<1e-4&&(g=x),m<1e-4&&(m=x),ja.initNonuniformCatmullRom(l.x,h.x,d.x,u.x,g,x,m),Qa.initNonuniformCatmullRom(l.y,h.y,d.y,u.y,g,x,m),tc.initNonuniformCatmullRom(l.z,h.z,d.z,u.z,g,x,m)}else this.curveType==="catmullrom"&&(ja.initCatmullRom(l.x,h.x,d.x,u.x,this.tension),Qa.initCatmullRom(l.y,h.y,d.y,u.y,this.tension),tc.initCatmullRom(l.z,h.z,d.z,u.z,this.tension));return n.set(ja.calc(c),Qa.calc(c),tc.calc(c)),n}copy(t){super.copy(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){let s=t.points[e];this.points.push(s.clone())}return this.closed=t.closed,this.curveType=t.curveType,this.tension=t.tension,this}toJSON(){let t=super.toJSON();t.points=[];for(let e=0,n=this.points.length;e<n;e++){let s=this.points[e];t.points.push(s.toArray())}return t.closed=this.closed,t.curveType=this.curveType,t.tension=this.tension,t}fromJSON(t){super.fromJSON(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){let s=t.points[e];this.points.push(new H().fromArray(s))}return this.closed=t.closed,this.curveType=t.curveType,this.tension=t.tension,this}};var $s=class i extends eo{constructor(t=1,e=0){let n=(1+Math.sqrt(5))/2,s=[-1,n,0,1,n,0,-1,-n,0,1,-n,0,0,-1,n,0,1,n,0,-1,-n,0,1,-n,n,0,-1,n,0,1,-n,0,-1,-n,0,1],r=[0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1];super(s,r,t,e),this.type="IcosahedronGeometry",this.parameters={radius:t,detail:e}}static fromJSON(t){return new i(t.radius,t.detail)}};var Gn=class i extends He{constructor(t=1,e=1,n=1,s=1){super(),this.type="PlaneGeometry",this.parameters={width:t,height:e,widthSegments:n,heightSegments:s};let r=t/2,o=e/2,a=Math.floor(n),c=Math.floor(s),l=a+1,u=c+1,h=t/a,d=e/c,p=[],g=[],x=[],m=[];for(let f=0;f<u;f++){let y=f*d-o;for(let b=0;b<l;b++){let v=b*h-r;g.push(v,-y,0),x.push(0,0,1),m.push(b/a),m.push(1-f/c)}}for(let f=0;f<c;f++)for(let y=0;y<a;y++){let b=y+l*f,v=y+l*(f+1),S=y+1+l*(f+1),w=y+1+l*f;p.push(b,v,w),p.push(v,S,w)}this.setIndex(p),this.setAttribute("position",new ce(g,3)),this.setAttribute("normal",new ce(x,3)),this.setAttribute("uv",new ce(m,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new i(t.width,t.height,t.widthSegments,t.heightSegments)}};var io=class extends ri{constructor(t){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=xh,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(t)}copy(t){return super.copy(t),this.depthPacking=t.depthPacking,this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this}},so=class extends ri{constructor(t){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(t)}copy(t){return super.copy(t),this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this}};function Vr(i,t){return!i||i.constructor===t?i:typeof t.BYTES_PER_ELEMENT=="number"?new t(i):Array.prototype.slice.call(i)}function Od(i){return ArrayBuffer.isView(i)&&!(i instanceof DataView)}var Ii=class{constructor(t,e,n,s){this.parameterPositions=t,this._cachedIndex=0,this.resultBuffer=s!==void 0?s:new e.constructor(n),this.sampleValues=e,this.valueSize=n,this.settings=null,this.DefaultSettings_={}}evaluate(t){let e=this.parameterPositions,n=this._cachedIndex,s=e[n],r=e[n-1];n:{t:{let o;e:{i:if(!(t<s)){for(let a=n+2;;){if(s===void 0){if(t<r)break i;return n=e.length,this._cachedIndex=n,this.copySampleValue_(n-1)}if(n===a)break;if(r=s,s=e[++n],t<s)break t}o=e.length;break e}if(!(t>=r)){let a=e[1];t<a&&(n=2,r=a);for(let c=n-2;;){if(r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===c)break;if(s=r,r=e[--n-1],t>=r)break t}o=n,n=0;break e}break n}for(;n<o;){let a=n+o>>>1;t<e[a]?o=a:n=a+1}if(s=e[n],r=e[n-1],r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(s===void 0)return n=e.length,this._cachedIndex=n,this.copySampleValue_(n-1)}this._cachedIndex=n,this.intervalChanged_(n,r,s)}return this.interpolate_(n,r,t,s)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(t){let e=this.resultBuffer,n=this.sampleValues,s=this.valueSize,r=t*s;for(let o=0;o!==s;++o)e[o]=n[r+o];return e}interpolate_(){throw new Error("call to abstract method")}intervalChanged_(){}},ro=class extends Ii{constructor(t,e,n,s){super(t,e,n,s),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:ec,endingEnd:ec}}intervalChanged_(t,e,n){let s=this.parameterPositions,r=t-2,o=t+1,a=s[r],c=s[o];if(a===void 0)switch(this.getSettings_().endingStart){case nc:r=t,a=2*e-n;break;case ic:r=s.length-2,a=e+s[r]-s[r+1];break;default:r=t,a=n}if(c===void 0)switch(this.getSettings_().endingEnd){case nc:o=t,c=2*n-e;break;case ic:o=1,c=n+s[1]-s[0];break;default:o=t-1,c=e}let l=(n-e)*.5,u=this.valueSize;this._weightPrev=l/(e-a),this._weightNext=l/(c-n),this._offsetPrev=r*u,this._offsetNext=o*u}interpolate_(t,e,n,s){let r=this.resultBuffer,o=this.sampleValues,a=this.valueSize,c=t*a,l=c-a,u=this._offsetPrev,h=this._offsetNext,d=this._weightPrev,p=this._weightNext,g=(n-e)/(s-e),x=g*g,m=x*g,f=-d*m+2*d*x-d*g,y=(1+d)*m+(-1.5-2*d)*x+(-.5+d)*g+1,b=(-1-p)*m+(1.5+p)*x+.5*g,v=p*m-p*x;for(let S=0;S!==a;++S)r[S]=f*o[u+S]+y*o[l+S]+b*o[c+S]+v*o[h+S];return r}},oo=class extends Ii{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t,e,n,s){let r=this.resultBuffer,o=this.sampleValues,a=this.valueSize,c=t*a,l=c-a,u=(n-e)/(s-e),h=1-u;for(let d=0;d!==a;++d)r[d]=o[l+d]*h+o[c+d]*u;return r}},ao=class extends Ii{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t){return this.copySampleValue_(t-1)}},un=class{constructor(t,e,n,s){if(t===void 0)throw new Error("THREE.KeyframeTrack: track name is undefined");if(e===void 0||e.length===0)throw new Error("THREE.KeyframeTrack: no keyframes in track named "+t);this.name=t,this.times=Vr(e,this.TimeBufferType),this.values=Vr(n,this.ValueBufferType),this.setInterpolation(s||this.DefaultInterpolation)}static toJSON(t){let e=t.constructor,n;if(e.toJSON!==this.toJSON)n=e.toJSON(t);else{n={name:t.name,times:Vr(t.times,Array),values:Vr(t.values,Array)};let s=t.getInterpolation();s!==t.DefaultInterpolation&&(n.interpolation=s)}return n.type=t.ValueTypeName,n}InterpolantFactoryMethodDiscrete(t){return new ao(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodLinear(t){return new oo(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodSmooth(t){return new ro(this.times,this.values,this.getValueSize(),t)}setInterpolation(t){let e;switch(t){case Ls:e=this.InterpolantFactoryMethodDiscrete;break;case Yr:e=this.InterpolantFactoryMethodLinear;break;case Hr:e=this.InterpolantFactoryMethodSmooth;break}if(e===void 0){let n="unsupported interpolation for "+this.ValueTypeName+" keyframe track named "+this.name;if(this.createInterpolant===void 0)if(t!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw new Error(n);return console.warn("THREE.KeyframeTrack:",n),this}return this.createInterpolant=e,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return Ls;case this.InterpolantFactoryMethodLinear:return Yr;case this.InterpolantFactoryMethodSmooth:return Hr}}getValueSize(){return this.values.length/this.times.length}shift(t){if(t!==0){let e=this.times;for(let n=0,s=e.length;n!==s;++n)e[n]+=t}return this}scale(t){if(t!==1){let e=this.times;for(let n=0,s=e.length;n!==s;++n)e[n]*=t}return this}trim(t,e){let n=this.times,s=n.length,r=0,o=s-1;for(;r!==s&&n[r]<t;)++r;for(;o!==-1&&n[o]>e;)--o;if(++o,r!==0||o!==s){r>=o&&(o=Math.max(o,1),r=o-1);let a=this.getValueSize();this.times=n.slice(r,o),this.values=this.values.slice(r*a,o*a)}return this}validate(){let t=!0,e=this.getValueSize();e-Math.floor(e)!==0&&(console.error("THREE.KeyframeTrack: Invalid value size in track.",this),t=!1);let n=this.times,s=this.values,r=n.length;r===0&&(console.error("THREE.KeyframeTrack: Track is empty.",this),t=!1);let o=null;for(let a=0;a!==r;a++){let c=n[a];if(typeof c=="number"&&isNaN(c)){console.error("THREE.KeyframeTrack: Time is not a valid number.",this,a,c),t=!1;break}if(o!==null&&o>c){console.error("THREE.KeyframeTrack: Out of order keys.",this,a,c,o),t=!1;break}o=c}if(s!==void 0&&Od(s))for(let a=0,c=s.length;a!==c;++a){let l=s[a];if(isNaN(l)){console.error("THREE.KeyframeTrack: Value is not a valid number.",this,a,l),t=!1;break}}return t}optimize(){let t=this.times.slice(),e=this.values.slice(),n=this.getValueSize(),s=this.getInterpolation()===Hr,r=t.length-1,o=1;for(let a=1;a<r;++a){let c=!1,l=t[a],u=t[a+1];if(l!==u&&(a!==1||l!==t[0]))if(s)c=!0;else{let h=a*n,d=h-n,p=h+n;for(let g=0;g!==n;++g){let x=e[h+g];if(x!==e[d+g]||x!==e[p+g]){c=!0;break}}}if(c){if(a!==o){t[o]=t[a];let h=a*n,d=o*n;for(let p=0;p!==n;++p)e[d+p]=e[h+p]}++o}}if(r>0){t[o]=t[r];for(let a=r*n,c=o*n,l=0;l!==n;++l)e[c+l]=e[a+l];++o}return o!==t.length?(this.times=t.slice(0,o),this.values=e.slice(0,o*n)):(this.times=t,this.values=e),this}clone(){let t=this.times.slice(),e=this.values.slice(),n=this.constructor,s=new n(this.name,t,e);return s.createInterpolant=this.createInterpolant,s}};un.prototype.ValueTypeName="";un.prototype.TimeBufferType=Float32Array;un.prototype.ValueBufferType=Float32Array;un.prototype.DefaultInterpolation=Yr;var oi=class extends un{constructor(t,e,n){super(t,e,n)}};oi.prototype.ValueTypeName="bool";oi.prototype.ValueBufferType=Array;oi.prototype.DefaultInterpolation=Ls;oi.prototype.InterpolantFactoryMethodLinear=void 0;oi.prototype.InterpolantFactoryMethodSmooth=void 0;var co=class extends un{constructor(t,e,n,s){super(t,e,n,s)}};co.prototype.ValueTypeName="color";var lo=class extends un{constructor(t,e,n,s){super(t,e,n,s)}};lo.prototype.ValueTypeName="number";var ho=class extends Ii{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t,e,n,s){let r=this.resultBuffer,o=this.sampleValues,a=this.valueSize,c=(n-e)/(s-e),l=t*a;for(let u=l+a;l!==u;l+=4)ln.slerpFlat(r,0,o,l-a,o,l,c);return r}},Js=class extends un{constructor(t,e,n,s){super(t,e,n,s)}InterpolantFactoryMethodLinear(t){return new ho(this.times,this.values,this.getValueSize(),t)}};Js.prototype.ValueTypeName="quaternion";Js.prototype.InterpolantFactoryMethodSmooth=void 0;var ai=class extends un{constructor(t,e,n){super(t,e,n)}};ai.prototype.ValueTypeName="string";ai.prototype.ValueBufferType=Array;ai.prototype.DefaultInterpolation=Ls;ai.prototype.InterpolantFactoryMethodLinear=void 0;ai.prototype.InterpolantFactoryMethodSmooth=void 0;var uo=class extends un{constructor(t,e,n,s){super(t,e,n,s)}};uo.prototype.ValueTypeName="vector";var fo=class{constructor(t,e,n){let s=this,r=!1,o=0,a=0,c,l=[];this.onStart=void 0,this.onLoad=t,this.onProgress=e,this.onError=n,this.abortController=new AbortController,this.itemStart=function(u){a++,r===!1&&s.onStart!==void 0&&s.onStart(u,o,a),r=!0},this.itemEnd=function(u){o++,s.onProgress!==void 0&&s.onProgress(u,o,a),o===a&&(r=!1,s.onLoad!==void 0&&s.onLoad())},this.itemError=function(u){s.onError!==void 0&&s.onError(u)},this.resolveURL=function(u){return c?c(u):u},this.setURLModifier=function(u){return c=u,this},this.addHandler=function(u,h){return l.push(u,h),this},this.removeHandler=function(u){let h=l.indexOf(u);return h!==-1&&l.splice(h,2),this},this.getHandler=function(u){for(let h=0,d=l.length;h<d;h+=2){let p=l[h],g=l[h+1];if(p.global&&(p.lastIndex=0),p.test(u))return g}return null},this.abort=function(){return this.abortController.abort(),this.abortController=new AbortController,this}}},Lh=new fo,po=class{constructor(t){this.manager=t!==void 0?t:Lh,this.crossOrigin="anonymous",this.withCredentials=!1,this.path="",this.resourcePath="",this.requestHeader={}}load(){}loadAsync(t,e){let n=this;return new Promise(function(s,r){n.load(t,s,e,r)})}parse(){}setCrossOrigin(t){return this.crossOrigin=t,this}setWithCredentials(t){return this.withCredentials=t,this}setPath(t){return this.path=t,this}setResourcePath(t){return this.resourcePath=t,this}setRequestHeader(t){return this.requestHeader=t,this}abort(){return this}};po.DEFAULT_MATERIAL_NAME="__DEFAULT";var mo=class extends Hs{constructor(t=-1,e=1,n=1,s=-1,r=.1,o=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=t,this.right=e,this.top=n,this.bottom=s,this.near=r,this.far=o,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.left=t.left,this.right=t.right,this.top=t.top,this.bottom=t.bottom,this.near=t.near,this.far=t.far,this.zoom=t.zoom,this.view=t.view===null?null:Object.assign({},t.view),this}setViewOffset(t,e,n,s,r,o){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let t=(this.right-this.left)/(2*this.zoom),e=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,s=(this.top+this.bottom)/2,r=n-t,o=n+t,a=s+e,c=s-e;if(this.view!==null&&this.view.enabled){let l=(this.right-this.left)/this.view.fullWidth/this.zoom,u=(this.top-this.bottom)/this.view.fullHeight/this.zoom;r+=l*this.view.offsetX,o=r+l*this.view.width,a-=u*this.view.offsetY,c=a-u*this.view.height}this.projectionMatrix.makeOrthographic(r,o,a,c,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){let e=super.toJSON(t);return e.object.zoom=this.zoom,e.object.left=this.left,e.object.right=this.right,e.object.top=this.top,e.object.bottom=this.bottom,e.object.near=this.near,e.object.far=this.far,this.view!==null&&(e.object.view=Object.assign({},this.view)),e}};var go=class extends ke{constructor(t=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=t}};var Ec="\\[\\]\\.:\\/",Bd=new RegExp("["+Ec+"]","g"),Ac="[^"+Ec+"]",zd="[^"+Ec.replace("\\.","")+"]",kd=/((?:WC+[\/:])*)/.source.replace("WC",Ac),Vd=/(WCOD+)?/.source.replace("WCOD",zd),Hd=/(?:\.(WC+)(?:\[(.+)\])?)?/.source.replace("WC",Ac),Gd=/\.(WC+)(?:\[(.+)\])?/.source.replace("WC",Ac),Wd=new RegExp("^"+kd+Vd+Hd+Gd+"$"),Xd=["material","materials","bones","map"],ac=class{constructor(t,e,n){let s=n||ye.parseTrackName(e);this._targetGroup=t,this._bindings=t.subscribe_(e,s)}getValue(t,e){this.bind();let n=this._targetGroup.nCachedObjects_,s=this._bindings[n];s!==void 0&&s.getValue(t,e)}setValue(t,e){let n=this._bindings;for(let s=this._targetGroup.nCachedObjects_,r=n.length;s!==r;++s)n[s].setValue(t,e)}bind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,n=t.length;e!==n;++e)t[e].bind()}unbind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,n=t.length;e!==n;++e)t[e].unbind()}},ye=class i{constructor(t,e,n){this.path=e,this.parsedPath=n||i.parseTrackName(e),this.node=i.findNode(t,this.parsedPath.nodeName),this.rootNode=t,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(t,e,n){return t&&t.isAnimationObjectGroup?new i.Composite(t,e,n):new i(t,e,n)}static sanitizeNodeName(t){return t.replace(/\s/g,"_").replace(Bd,"")}static parseTrackName(t){let e=Wd.exec(t);if(e===null)throw new Error("PropertyBinding: Cannot parse trackName: "+t);let n={nodeName:e[2],objectName:e[3],objectIndex:e[4],propertyName:e[5],propertyIndex:e[6]},s=n.nodeName&&n.nodeName.lastIndexOf(".");if(s!==void 0&&s!==-1){let r=n.nodeName.substring(s+1);Xd.indexOf(r)!==-1&&(n.nodeName=n.nodeName.substring(0,s),n.objectName=r)}if(n.propertyName===null||n.propertyName.length===0)throw new Error("PropertyBinding: can not parse propertyName from trackName: "+t);return n}static findNode(t,e){if(e===void 0||e===""||e==="."||e===-1||e===t.name||e===t.uuid)return t;if(t.skeleton){let n=t.skeleton.getBoneByName(e);if(n!==void 0)return n}if(t.children){let n=function(r){for(let o=0;o<r.length;o++){let a=r[o];if(a.name===e||a.uuid===e)return a;let c=n(a.children);if(c)return c}return null},s=n(t.children);if(s)return s}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(t,e){t[e]=this.targetObject[this.propertyName]}_getValue_array(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)t[e++]=n[s]}_getValue_arrayElement(t,e){t[e]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(t,e){this.resolvedProperty.toArray(t,e)}_setValue_direct(t,e){this.targetObject[this.propertyName]=t[e]}_setValue_direct_setNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++]}_setValue_array_setNeedsUpdate(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(t,e){this.resolvedProperty[this.propertyIndex]=t[e]}_setValue_arrayElement_setNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(t,e){this.resolvedProperty.fromArray(t,e)}_setValue_fromArray_setNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(t,e){this.bind(),this.getValue(t,e)}_setValue_unbound(t,e){this.bind(),this.setValue(t,e)}bind(){let t=this.node,e=this.parsedPath,n=e.objectName,s=e.propertyName,r=e.propertyIndex;if(t||(t=i.findNode(this.rootNode,e.nodeName),this.node=t),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!t){console.warn("THREE.PropertyBinding: No target node found for track: "+this.path+".");return}if(n){let l=e.objectIndex;switch(n){case"materials":if(!t.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.materials){console.error("THREE.PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.",this);return}t=t.material.materials;break;case"bones":if(!t.skeleton){console.error("THREE.PropertyBinding: Can not bind to bones as node does not have a skeleton.",this);return}t=t.skeleton.bones;for(let u=0;u<t.length;u++)if(t[u].name===l){l=u;break}break;case"map":if("map"in t){t=t.map;break}if(!t.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.map){console.error("THREE.PropertyBinding: Can not bind to material.map as node.material does not have a map.",this);return}t=t.material.map;break;default:if(t[n]===void 0){console.error("THREE.PropertyBinding: Can not bind to objectName of node undefined.",this);return}t=t[n]}if(l!==void 0){if(t[l]===void 0){console.error("THREE.PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.",this,t);return}t=t[l]}}let o=t[s];if(o===void 0){let l=e.nodeName;console.error("THREE.PropertyBinding: Trying to update property for track: "+l+"."+s+" but it wasn't found.",t);return}let a=this.Versioning.None;this.targetObject=t,t.isMaterial===!0?a=this.Versioning.NeedsUpdate:t.isObject3D===!0&&(a=this.Versioning.MatrixWorldNeedsUpdate);let c=this.BindingType.Direct;if(r!==void 0){if(s==="morphTargetInfluences"){if(!t.geometry){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.",this);return}if(!t.geometry.morphAttributes){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.",this);return}t.morphTargetDictionary[r]!==void 0&&(r=t.morphTargetDictionary[r])}c=this.BindingType.ArrayElement,this.resolvedProperty=o,this.propertyIndex=r}else o.fromArray!==void 0&&o.toArray!==void 0?(c=this.BindingType.HasFromToArray,this.resolvedProperty=o):Array.isArray(o)?(c=this.BindingType.EntireArray,this.resolvedProperty=o):this.propertyName=s;this.getValue=this.GetterByBindingType[c],this.setValue=this.SetterByBindingTypeAndVersioning[c][a]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}};ye.Composite=ac;ye.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3};ye.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2};ye.prototype.GetterByBindingType=[ye.prototype._getValue_direct,ye.prototype._getValue_array,ye.prototype._getValue_arrayElement,ye.prototype._getValue_toArray];ye.prototype.SetterByBindingTypeAndVersioning=[[ye.prototype._setValue_direct,ye.prototype._setValue_direct_setNeedsUpdate,ye.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[ye.prototype._setValue_array,ye.prototype._setValue_array_setNeedsUpdate,ye.prototype._setValue_array_setMatrixWorldNeedsUpdate],[ye.prototype._setValue_arrayElement,ye.prototype._setValue_arrayElement_setNeedsUpdate,ye.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[ye.prototype._setValue_fromArray,ye.prototype._setValue_fromArray_setNeedsUpdate,ye.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];var z1=new Float32Array(1);function Cc(i,t,e,n){let s=qd(n);switch(e){case vc:return i*t;case Io:return i*t/s.components*s.byteLength;case Po:return i*t/s.components*s.byteLength;case yc:return i*t*2/s.components*s.byteLength;case Lo:return i*t*2/s.components*s.byteLength;case _c:return i*t*3/s.components*s.byteLength;case xn:return i*t*4/s.components*s.byteLength;case Do:return i*t*4/s.components*s.byteLength;case Qs:case tr:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case er:case nr:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case Fo:case Oo:return Math.max(i,16)*Math.max(t,8)/4;case Uo:case No:return Math.max(i,8)*Math.max(t,8)/2;case Bo:case zo:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case ko:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case Vo:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case Ho:return Math.floor((i+4)/5)*Math.floor((t+3)/4)*16;case Go:return Math.floor((i+4)/5)*Math.floor((t+4)/5)*16;case Wo:return Math.floor((i+5)/6)*Math.floor((t+4)/5)*16;case Xo:return Math.floor((i+5)/6)*Math.floor((t+5)/6)*16;case qo:return Math.floor((i+7)/8)*Math.floor((t+4)/5)*16;case Yo:return Math.floor((i+7)/8)*Math.floor((t+5)/6)*16;case Zo:return Math.floor((i+7)/8)*Math.floor((t+7)/8)*16;case $o:return Math.floor((i+9)/10)*Math.floor((t+4)/5)*16;case Jo:return Math.floor((i+9)/10)*Math.floor((t+5)/6)*16;case Ko:return Math.floor((i+9)/10)*Math.floor((t+7)/8)*16;case jo:return Math.floor((i+9)/10)*Math.floor((t+9)/10)*16;case Qo:return Math.floor((i+11)/12)*Math.floor((t+9)/10)*16;case ta:return Math.floor((i+11)/12)*Math.floor((t+11)/12)*16;case ea:case na:case ia:return Math.ceil(i/4)*Math.ceil(t/4)*16;case sa:case ra:return Math.ceil(i/4)*Math.ceil(t/4)*8;case oa:case aa:return Math.ceil(i/4)*Math.ceil(t/4)*16}throw new Error(`Unable to determine texture byte length for ${e} format.`)}function qd(i){switch(i){case In:case pc:return{byteLength:1,components:1};case us:case mc:case ds:return{byteLength:2,components:1};case Co:case Ro:return{byteLength:2,components:4};case hi:case Ao:case bn:return{byteLength:4,components:1};case gc:case xc:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${i}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:"180"}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__="180");/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function nu(){let i=null,t=!1,e=null,n=null;function s(r,o){e(r,o),n=i.requestAnimationFrame(s)}return{start:function(){t!==!0&&e!==null&&(n=i.requestAnimationFrame(s),t=!0)},stop:function(){i.cancelAnimationFrame(n),t=!1},setAnimationLoop:function(r){e=r},setContext:function(r){i=r}}}function Zd(i){let t=new WeakMap;function e(a,c){let l=a.array,u=a.usage,h=l.byteLength,d=i.createBuffer();i.bindBuffer(c,d),i.bufferData(c,l,u),a.onUploadCallback();let p;if(l instanceof Float32Array)p=i.FLOAT;else if(typeof Float16Array<"u"&&l instanceof Float16Array)p=i.HALF_FLOAT;else if(l instanceof Uint16Array)a.isFloat16BufferAttribute?p=i.HALF_FLOAT:p=i.UNSIGNED_SHORT;else if(l instanceof Int16Array)p=i.SHORT;else if(l instanceof Uint32Array)p=i.UNSIGNED_INT;else if(l instanceof Int32Array)p=i.INT;else if(l instanceof Int8Array)p=i.BYTE;else if(l instanceof Uint8Array)p=i.UNSIGNED_BYTE;else if(l instanceof Uint8ClampedArray)p=i.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+l);return{buffer:d,type:p,bytesPerElement:l.BYTES_PER_ELEMENT,version:a.version,size:h}}function n(a,c,l){let u=c.array,h=c.updateRanges;if(i.bindBuffer(l,a),h.length===0)i.bufferSubData(l,0,u);else{h.sort((p,g)=>p.start-g.start);let d=0;for(let p=1;p<h.length;p++){let g=h[d],x=h[p];x.start<=g.start+g.count+1?g.count=Math.max(g.count,x.start+x.count-g.start):(++d,h[d]=x)}h.length=d+1;for(let p=0,g=h.length;p<g;p++){let x=h[p];i.bufferSubData(l,x.start*u.BYTES_PER_ELEMENT,u,x.start,x.count)}c.clearUpdateRanges()}c.onUploadCallback()}function s(a){return a.isInterleavedBufferAttribute&&(a=a.data),t.get(a)}function r(a){a.isInterleavedBufferAttribute&&(a=a.data);let c=t.get(a);c&&(i.deleteBuffer(c.buffer),t.delete(a))}function o(a,c){if(a.isInterleavedBufferAttribute&&(a=a.data),a.isGLBufferAttribute){let u=t.get(a);(!u||u.version<a.version)&&t.set(a,{buffer:a.buffer,type:a.type,bytesPerElement:a.elementSize,version:a.version});return}let l=t.get(a);if(l===void 0)t.set(a,e(a,c));else if(l.version<a.version){if(l.size!==a.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(l.buffer,a,c),l.version=a.version}}return{get:s,remove:r,update:o}}var $d=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,Jd=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,Kd=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,jd=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Qd=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,tf=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,ef=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,nf=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,sf=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,rf=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,of=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,af=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,cf=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,lf=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,hf=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,uf=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,df=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,ff=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,pf=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,mf=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,gf=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,xf=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,vf=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,_f=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,yf=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,Mf=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,bf=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Sf=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,wf=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,Tf=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,Ef="gl_FragColor = linearToOutputTexel( gl_FragColor );",Af=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,Cf=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,Rf=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,If=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,Pf=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,Lf=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,Df=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,Uf=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,Ff=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,Nf=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,Of=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,Bf=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,zf=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,kf=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,Vf=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,Hf=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,Gf=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Wf=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,Xf=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,qf=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,Yf=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,Zf=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,$f=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,Jf=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Kf=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,jf=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,Qf=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,tp=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,ep=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,np=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,ip=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,sp=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,rp=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,op=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,ap=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,cp=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,lp=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,hp=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,up=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,dp=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,fp=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,pp=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,mp=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,gp=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,xp=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,vp=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,_p=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,yp=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Mp=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,bp=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Sp=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,wp=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,Tp=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,Ep=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,Ap=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Cp=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,Rp=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Ip=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,Pp=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		float depth = unpackRGBAToDepth( texture2D( depths, uv ) );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			return step( depth, compare );
		#else
			return step( compare, depth );
		#endif
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow( sampler2D shadow, vec2 uv, float compare ) {
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			float hard_shadow = step( distribution.x, compare );
		#else
			float hard_shadow = step( compare, distribution.x );
		#endif
		if ( hard_shadow != 1.0 ) {
			float distance = compare - distribution.x;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,Lp=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,Dp=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,Up=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,Fp=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,Np=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,Op=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,Bp=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,zp=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,kp=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,Vp=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,Hp=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,Gp=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,Wp=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,Xp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,qp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Yp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,Zp=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`,$p=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Jp=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Kp=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,jp=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Qp=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,tm=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,em=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,nm=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,im=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,sm=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,rm=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,om=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,am=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,cm=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,lm=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,hm=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,um=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,dm=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,fm=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,pm=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,mm=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,gm=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,xm=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,vm=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,_m=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,ym=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Mm=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,bm=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Sm=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,wm=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Tm=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Em=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Am=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Cm=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,qt={alphahash_fragment:$d,alphahash_pars_fragment:Jd,alphamap_fragment:Kd,alphamap_pars_fragment:jd,alphatest_fragment:Qd,alphatest_pars_fragment:tf,aomap_fragment:ef,aomap_pars_fragment:nf,batching_pars_vertex:sf,batching_vertex:rf,begin_vertex:of,beginnormal_vertex:af,bsdfs:cf,iridescence_fragment:lf,bumpmap_pars_fragment:hf,clipping_planes_fragment:uf,clipping_planes_pars_fragment:df,clipping_planes_pars_vertex:ff,clipping_planes_vertex:pf,color_fragment:mf,color_pars_fragment:gf,color_pars_vertex:xf,color_vertex:vf,common:_f,cube_uv_reflection_fragment:yf,defaultnormal_vertex:Mf,displacementmap_pars_vertex:bf,displacementmap_vertex:Sf,emissivemap_fragment:wf,emissivemap_pars_fragment:Tf,colorspace_fragment:Ef,colorspace_pars_fragment:Af,envmap_fragment:Cf,envmap_common_pars_fragment:Rf,envmap_pars_fragment:If,envmap_pars_vertex:Pf,envmap_physical_pars_fragment:Hf,envmap_vertex:Lf,fog_vertex:Df,fog_pars_vertex:Uf,fog_fragment:Ff,fog_pars_fragment:Nf,gradientmap_pars_fragment:Of,lightmap_pars_fragment:Bf,lights_lambert_fragment:zf,lights_lambert_pars_fragment:kf,lights_pars_begin:Vf,lights_toon_fragment:Gf,lights_toon_pars_fragment:Wf,lights_phong_fragment:Xf,lights_phong_pars_fragment:qf,lights_physical_fragment:Yf,lights_physical_pars_fragment:Zf,lights_fragment_begin:$f,lights_fragment_maps:Jf,lights_fragment_end:Kf,logdepthbuf_fragment:jf,logdepthbuf_pars_fragment:Qf,logdepthbuf_pars_vertex:tp,logdepthbuf_vertex:ep,map_fragment:np,map_pars_fragment:ip,map_particle_fragment:sp,map_particle_pars_fragment:rp,metalnessmap_fragment:op,metalnessmap_pars_fragment:ap,morphinstance_vertex:cp,morphcolor_vertex:lp,morphnormal_vertex:hp,morphtarget_pars_vertex:up,morphtarget_vertex:dp,normal_fragment_begin:fp,normal_fragment_maps:pp,normal_pars_fragment:mp,normal_pars_vertex:gp,normal_vertex:xp,normalmap_pars_fragment:vp,clearcoat_normal_fragment_begin:_p,clearcoat_normal_fragment_maps:yp,clearcoat_pars_fragment:Mp,iridescence_pars_fragment:bp,opaque_fragment:Sp,packing:wp,premultiplied_alpha_fragment:Tp,project_vertex:Ep,dithering_fragment:Ap,dithering_pars_fragment:Cp,roughnessmap_fragment:Rp,roughnessmap_pars_fragment:Ip,shadowmap_pars_fragment:Pp,shadowmap_pars_vertex:Lp,shadowmap_vertex:Dp,shadowmask_pars_fragment:Up,skinbase_vertex:Fp,skinning_pars_vertex:Np,skinning_vertex:Op,skinnormal_vertex:Bp,specularmap_fragment:zp,specularmap_pars_fragment:kp,tonemapping_fragment:Vp,tonemapping_pars_fragment:Hp,transmission_fragment:Gp,transmission_pars_fragment:Wp,uv_pars_fragment:Xp,uv_pars_vertex:qp,uv_vertex:Yp,worldpos_vertex:Zp,background_vert:$p,background_frag:Jp,backgroundCube_vert:Kp,backgroundCube_frag:jp,cube_vert:Qp,cube_frag:tm,depth_vert:em,depth_frag:nm,distanceRGBA_vert:im,distanceRGBA_frag:sm,equirect_vert:rm,equirect_frag:om,linedashed_vert:am,linedashed_frag:cm,meshbasic_vert:lm,meshbasic_frag:hm,meshlambert_vert:um,meshlambert_frag:dm,meshmatcap_vert:fm,meshmatcap_frag:pm,meshnormal_vert:mm,meshnormal_frag:gm,meshphong_vert:xm,meshphong_frag:vm,meshphysical_vert:_m,meshphysical_frag:ym,meshtoon_vert:Mm,meshtoon_frag:bm,points_vert:Sm,points_frag:wm,shadow_vert:Tm,shadow_frag:Em,sprite_vert:Am,sprite_frag:Cm},pt={common:{diffuse:{value:new Yt(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Gt},alphaMap:{value:null},alphaMapTransform:{value:new Gt},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Gt}},envmap:{envMap:{value:null},envMapRotation:{value:new Gt},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Gt}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Gt}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Gt},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Gt},normalScale:{value:new $t(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Gt},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Gt}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Gt}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Gt}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new Yt(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new Yt(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Gt},alphaTest:{value:0},uvTransform:{value:new Gt}},sprite:{diffuse:{value:new Yt(16777215)},opacity:{value:1},center:{value:new $t(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Gt},alphaMap:{value:null},alphaMapTransform:{value:new Gt},alphaTest:{value:0}}},Pn={basic:{uniforms:Ge([pt.common,pt.specularmap,pt.envmap,pt.aomap,pt.lightmap,pt.fog]),vertexShader:qt.meshbasic_vert,fragmentShader:qt.meshbasic_frag},lambert:{uniforms:Ge([pt.common,pt.specularmap,pt.envmap,pt.aomap,pt.lightmap,pt.emissivemap,pt.bumpmap,pt.normalmap,pt.displacementmap,pt.fog,pt.lights,{emissive:{value:new Yt(0)}}]),vertexShader:qt.meshlambert_vert,fragmentShader:qt.meshlambert_frag},phong:{uniforms:Ge([pt.common,pt.specularmap,pt.envmap,pt.aomap,pt.lightmap,pt.emissivemap,pt.bumpmap,pt.normalmap,pt.displacementmap,pt.fog,pt.lights,{emissive:{value:new Yt(0)},specular:{value:new Yt(1118481)},shininess:{value:30}}]),vertexShader:qt.meshphong_vert,fragmentShader:qt.meshphong_frag},standard:{uniforms:Ge([pt.common,pt.envmap,pt.aomap,pt.lightmap,pt.emissivemap,pt.bumpmap,pt.normalmap,pt.displacementmap,pt.roughnessmap,pt.metalnessmap,pt.fog,pt.lights,{emissive:{value:new Yt(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:qt.meshphysical_vert,fragmentShader:qt.meshphysical_frag},toon:{uniforms:Ge([pt.common,pt.aomap,pt.lightmap,pt.emissivemap,pt.bumpmap,pt.normalmap,pt.displacementmap,pt.gradientmap,pt.fog,pt.lights,{emissive:{value:new Yt(0)}}]),vertexShader:qt.meshtoon_vert,fragmentShader:qt.meshtoon_frag},matcap:{uniforms:Ge([pt.common,pt.bumpmap,pt.normalmap,pt.displacementmap,pt.fog,{matcap:{value:null}}]),vertexShader:qt.meshmatcap_vert,fragmentShader:qt.meshmatcap_frag},points:{uniforms:Ge([pt.points,pt.fog]),vertexShader:qt.points_vert,fragmentShader:qt.points_frag},dashed:{uniforms:Ge([pt.common,pt.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:qt.linedashed_vert,fragmentShader:qt.linedashed_frag},depth:{uniforms:Ge([pt.common,pt.displacementmap]),vertexShader:qt.depth_vert,fragmentShader:qt.depth_frag},normal:{uniforms:Ge([pt.common,pt.bumpmap,pt.normalmap,pt.displacementmap,{opacity:{value:1}}]),vertexShader:qt.meshnormal_vert,fragmentShader:qt.meshnormal_frag},sprite:{uniforms:Ge([pt.sprite,pt.fog]),vertexShader:qt.sprite_vert,fragmentShader:qt.sprite_frag},background:{uniforms:{uvTransform:{value:new Gt},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:qt.background_vert,fragmentShader:qt.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Gt}},vertexShader:qt.backgroundCube_vert,fragmentShader:qt.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:qt.cube_vert,fragmentShader:qt.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:qt.equirect_vert,fragmentShader:qt.equirect_frag},distanceRGBA:{uniforms:Ge([pt.common,pt.displacementmap,{referencePosition:{value:new H},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:qt.distanceRGBA_vert,fragmentShader:qt.distanceRGBA_frag},shadow:{uniforms:Ge([pt.lights,pt.fog,{color:{value:new Yt(0)},opacity:{value:1}}]),vertexShader:qt.shadow_vert,fragmentShader:qt.shadow_frag}};Pn.physical={uniforms:Ge([Pn.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Gt},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Gt},clearcoatNormalScale:{value:new $t(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Gt},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Gt},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Gt},sheen:{value:0},sheenColor:{value:new Yt(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Gt},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Gt},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Gt},transmissionSamplerSize:{value:new $t},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Gt},attenuationDistance:{value:0},attenuationColor:{value:new Yt(0)},specularColor:{value:new Yt(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Gt},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Gt},anisotropyVector:{value:new $t},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Gt}}]),vertexShader:qt.meshphysical_vert,fragmentShader:qt.meshphysical_frag};var ca={r:0,b:0,g:0},Ui=new Cn,Rm=new jt;function Im(i,t,e,n,s,r,o){let a=new Yt(0),c=r===!0?0:1,l,u,h=null,d=0,p=null;function g(b){let v=b.isScene===!0?b.background:null;return v&&v.isTexture&&(v=(b.backgroundBlurriness>0?e:t).get(v)),v}function x(b){let v=!1,S=g(b);S===null?f(a,c):S&&S.isColor&&(f(S,1),v=!0);let w=i.xr.getEnvironmentBlendMode();w==="additive"?n.buffers.color.setClear(0,0,0,1,o):w==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,o),(i.autoClear||v)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),i.clear(i.autoClearColor,i.autoClearDepth,i.autoClearStencil))}function m(b,v){let S=g(v);S&&(S.isCubeTexture||S.mapping===Ks)?(u===void 0&&(u=new Te(new cs(1,1,1),new Jt({name:"BackgroundCubeMaterial",uniforms:Di(Pn.backgroundCube.uniforms),vertexShader:Pn.backgroundCube.vertexShader,fragmentShader:Pn.backgroundCube.fragmentShader,side:Ke,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),u.geometry.deleteAttribute("normal"),u.geometry.deleteAttribute("uv"),u.onBeforeRender=function(w,C,I){this.matrixWorld.copyPosition(I.matrixWorld)},Object.defineProperty(u.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),s.update(u)),Ui.copy(v.backgroundRotation),Ui.x*=-1,Ui.y*=-1,Ui.z*=-1,S.isCubeTexture&&S.isRenderTargetTexture===!1&&(Ui.y*=-1,Ui.z*=-1),u.material.uniforms.envMap.value=S,u.material.uniforms.flipEnvMap.value=S.isCubeTexture&&S.isRenderTargetTexture===!1?-1:1,u.material.uniforms.backgroundBlurriness.value=v.backgroundBlurriness,u.material.uniforms.backgroundIntensity.value=v.backgroundIntensity,u.material.uniforms.backgroundRotation.value.setFromMatrix4(Rm.makeRotationFromEuler(Ui)),u.material.toneMapped=Qt.getTransfer(S.colorSpace)!==ae,(h!==S||d!==S.version||p!==i.toneMapping)&&(u.material.needsUpdate=!0,h=S,d=S.version,p=i.toneMapping),u.layers.enableAll(),b.unshift(u,u.geometry,u.material,0,0,null)):S&&S.isTexture&&(l===void 0&&(l=new Te(new Gn(2,2),new Jt({name:"BackgroundMaterial",uniforms:Di(Pn.background.uniforms),vertexShader:Pn.background.vertexShader,fragmentShader:Pn.background.fragmentShader,side:Vn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),s.update(l)),l.material.uniforms.t2D.value=S,l.material.uniforms.backgroundIntensity.value=v.backgroundIntensity,l.material.toneMapped=Qt.getTransfer(S.colorSpace)!==ae,S.matrixAutoUpdate===!0&&S.updateMatrix(),l.material.uniforms.uvTransform.value.copy(S.matrix),(h!==S||d!==S.version||p!==i.toneMapping)&&(l.material.needsUpdate=!0,h=S,d=S.version,p=i.toneMapping),l.layers.enableAll(),b.unshift(l,l.geometry,l.material,0,0,null))}function f(b,v){b.getRGB(ca,wc(i)),n.buffers.color.setClear(ca.r,ca.g,ca.b,v,o)}function y(){u!==void 0&&(u.geometry.dispose(),u.material.dispose(),u=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return a},setClearColor:function(b,v=1){a.set(b),c=v,f(a,c)},getClearAlpha:function(){return c},setClearAlpha:function(b){c=b,f(a,c)},render:x,addToRenderList:m,dispose:y}}function Pm(i,t){let e=i.getParameter(i.MAX_VERTEX_ATTRIBS),n={},s=d(null),r=s,o=!1;function a(_,E,R,U,F){let O=!1,L=h(U,R,E);r!==L&&(r=L,l(r.object)),O=p(_,U,R,F),O&&g(_,U,R,F),F!==null&&t.update(F,i.ELEMENT_ARRAY_BUFFER),(O||o)&&(o=!1,v(_,E,R,U),F!==null&&i.bindBuffer(i.ELEMENT_ARRAY_BUFFER,t.get(F).buffer))}function c(){return i.createVertexArray()}function l(_){return i.bindVertexArray(_)}function u(_){return i.deleteVertexArray(_)}function h(_,E,R){let U=R.wireframe===!0,F=n[_.id];F===void 0&&(F={},n[_.id]=F);let O=F[E.id];O===void 0&&(O={},F[E.id]=O);let L=O[U];return L===void 0&&(L=d(c()),O[U]=L),L}function d(_){let E=[],R=[],U=[];for(let F=0;F<e;F++)E[F]=0,R[F]=0,U[F]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:E,enabledAttributes:R,attributeDivisors:U,object:_,attributes:{},index:null}}function p(_,E,R,U){let F=r.attributes,O=E.attributes,L=0,z=R.getAttributes();for(let N in z)if(z[N].location>=0){let j=F[N],Z=O[N];if(Z===void 0&&(N==="instanceMatrix"&&_.instanceMatrix&&(Z=_.instanceMatrix),N==="instanceColor"&&_.instanceColor&&(Z=_.instanceColor)),j===void 0||j.attribute!==Z||Z&&j.data!==Z.data)return!0;L++}return r.attributesNum!==L||r.index!==U}function g(_,E,R,U){let F={},O=E.attributes,L=0,z=R.getAttributes();for(let N in z)if(z[N].location>=0){let j=O[N];j===void 0&&(N==="instanceMatrix"&&_.instanceMatrix&&(j=_.instanceMatrix),N==="instanceColor"&&_.instanceColor&&(j=_.instanceColor));let Z={};Z.attribute=j,j&&j.data&&(Z.data=j.data),F[N]=Z,L++}r.attributes=F,r.attributesNum=L,r.index=U}function x(){let _=r.newAttributes;for(let E=0,R=_.length;E<R;E++)_[E]=0}function m(_){f(_,0)}function f(_,E){let R=r.newAttributes,U=r.enabledAttributes,F=r.attributeDivisors;R[_]=1,U[_]===0&&(i.enableVertexAttribArray(_),U[_]=1),F[_]!==E&&(i.vertexAttribDivisor(_,E),F[_]=E)}function y(){let _=r.newAttributes,E=r.enabledAttributes;for(let R=0,U=E.length;R<U;R++)E[R]!==_[R]&&(i.disableVertexAttribArray(R),E[R]=0)}function b(_,E,R,U,F,O,L){L===!0?i.vertexAttribIPointer(_,E,R,F,O):i.vertexAttribPointer(_,E,R,U,F,O)}function v(_,E,R,U){x();let F=U.attributes,O=R.getAttributes(),L=E.defaultAttributeValues;for(let z in O){let N=O[z];if(N.location>=0){let Y=F[z];if(Y===void 0&&(z==="instanceMatrix"&&_.instanceMatrix&&(Y=_.instanceMatrix),z==="instanceColor"&&_.instanceColor&&(Y=_.instanceColor)),Y!==void 0){let j=Y.normalized,Z=Y.itemSize,lt=t.get(Y);if(lt===void 0)continue;let At=lt.buffer,Ot=lt.type,St=lt.bytesPerElement,q=Ot===i.INT||Ot===i.UNSIGNED_INT||Y.gpuType===Ao;if(Y.isInterleavedBufferAttribute){let $=Y.data,at=$.stride,ht=Y.offset;if($.isInstancedInterleavedBuffer){for(let dt=0;dt<N.locationSize;dt++)f(N.location+dt,$.meshPerAttribute);_.isInstancedMesh!==!0&&U._maxInstanceCount===void 0&&(U._maxInstanceCount=$.meshPerAttribute*$.count)}else for(let dt=0;dt<N.locationSize;dt++)m(N.location+dt);i.bindBuffer(i.ARRAY_BUFFER,At);for(let dt=0;dt<N.locationSize;dt++)b(N.location+dt,Z/N.locationSize,Ot,j,at*St,(ht+Z/N.locationSize*dt)*St,q)}else{if(Y.isInstancedBufferAttribute){for(let $=0;$<N.locationSize;$++)f(N.location+$,Y.meshPerAttribute);_.isInstancedMesh!==!0&&U._maxInstanceCount===void 0&&(U._maxInstanceCount=Y.meshPerAttribute*Y.count)}else for(let $=0;$<N.locationSize;$++)m(N.location+$);i.bindBuffer(i.ARRAY_BUFFER,At);for(let $=0;$<N.locationSize;$++)b(N.location+$,Z/N.locationSize,Ot,j,Z*St,Z/N.locationSize*$*St,q)}}else if(L!==void 0){let j=L[z];if(j!==void 0)switch(j.length){case 2:i.vertexAttrib2fv(N.location,j);break;case 3:i.vertexAttrib3fv(N.location,j);break;case 4:i.vertexAttrib4fv(N.location,j);break;default:i.vertexAttrib1fv(N.location,j)}}}}y()}function S(){I();for(let _ in n){let E=n[_];for(let R in E){let U=E[R];for(let F in U)u(U[F].object),delete U[F];delete E[R]}delete n[_]}}function w(_){if(n[_.id]===void 0)return;let E=n[_.id];for(let R in E){let U=E[R];for(let F in U)u(U[F].object),delete U[F];delete E[R]}delete n[_.id]}function C(_){for(let E in n){let R=n[E];if(R[_.id]===void 0)continue;let U=R[_.id];for(let F in U)u(U[F].object),delete U[F];delete R[_.id]}}function I(){M(),o=!0,r!==s&&(r=s,l(r.object))}function M(){s.geometry=null,s.program=null,s.wireframe=!1}return{setup:a,reset:I,resetDefaultState:M,dispose:S,releaseStatesOfGeometry:w,releaseStatesOfProgram:C,initAttributes:x,enableAttribute:m,disableUnusedAttributes:y}}function Lm(i,t,e){let n;function s(l){n=l}function r(l,u){i.drawArrays(n,l,u),e.update(u,n,1)}function o(l,u,h){h!==0&&(i.drawArraysInstanced(n,l,u,h),e.update(u,n,h))}function a(l,u,h){if(h===0)return;t.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,l,0,u,0,h);let p=0;for(let g=0;g<h;g++)p+=u[g];e.update(p,n,1)}function c(l,u,h,d){if(h===0)return;let p=t.get("WEBGL_multi_draw");if(p===null)for(let g=0;g<l.length;g++)o(l[g],u[g],d[g]);else{p.multiDrawArraysInstancedWEBGL(n,l,0,u,0,d,0,h);let g=0;for(let x=0;x<h;x++)g+=u[x]*d[x];e.update(g,n,1)}}this.setMode=s,this.render=r,this.renderInstances=o,this.renderMultiDraw=a,this.renderMultiDrawInstances=c}function Dm(i,t,e,n){let s;function r(){if(s!==void 0)return s;if(t.has("EXT_texture_filter_anisotropic")===!0){let C=t.get("EXT_texture_filter_anisotropic");s=i.getParameter(C.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else s=0;return s}function o(C){return!(C!==xn&&n.convert(C)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_FORMAT))}function a(C){let I=C===ds&&(t.has("EXT_color_buffer_half_float")||t.has("EXT_color_buffer_float"));return!(C!==In&&n.convert(C)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_TYPE)&&C!==bn&&!I)}function c(C){if(C==="highp"){if(i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.HIGH_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.HIGH_FLOAT).precision>0)return"highp";C="mediump"}return C==="mediump"&&i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.MEDIUM_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let l=e.precision!==void 0?e.precision:"highp",u=c(l);u!==l&&(console.warn("THREE.WebGLRenderer:",l,"not supported, using",u,"instead."),l=u);let h=e.logarithmicDepthBuffer===!0,d=e.reversedDepthBuffer===!0&&t.has("EXT_clip_control"),p=i.getParameter(i.MAX_TEXTURE_IMAGE_UNITS),g=i.getParameter(i.MAX_VERTEX_TEXTURE_IMAGE_UNITS),x=i.getParameter(i.MAX_TEXTURE_SIZE),m=i.getParameter(i.MAX_CUBE_MAP_TEXTURE_SIZE),f=i.getParameter(i.MAX_VERTEX_ATTRIBS),y=i.getParameter(i.MAX_VERTEX_UNIFORM_VECTORS),b=i.getParameter(i.MAX_VARYING_VECTORS),v=i.getParameter(i.MAX_FRAGMENT_UNIFORM_VECTORS),S=g>0,w=i.getParameter(i.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:r,getMaxPrecision:c,textureFormatReadable:o,textureTypeReadable:a,precision:l,logarithmicDepthBuffer:h,reversedDepthBuffer:d,maxTextures:p,maxVertexTextures:g,maxTextureSize:x,maxCubemapSize:m,maxAttributes:f,maxVertexUniforms:y,maxVaryings:b,maxFragmentUniforms:v,vertexTextures:S,maxSamples:w}}function Um(i){let t=this,e=null,n=0,s=!1,r=!1,o=new Tn,a=new Gt,c={value:null,needsUpdate:!1};this.uniform=c,this.numPlanes=0,this.numIntersection=0,this.init=function(h,d){let p=h.length!==0||d||n!==0||s;return s=d,n=h.length,p},this.beginShadows=function(){r=!0,u(null)},this.endShadows=function(){r=!1},this.setGlobalState=function(h,d){e=u(h,d,0)},this.setState=function(h,d,p){let g=h.clippingPlanes,x=h.clipIntersection,m=h.clipShadows,f=i.get(h);if(!s||g===null||g.length===0||r&&!m)r?u(null):l();else{let y=r?0:n,b=y*4,v=f.clippingState||null;c.value=v,v=u(g,d,b,p);for(let S=0;S!==b;++S)v[S]=e[S];f.clippingState=v,this.numIntersection=x?this.numPlanes:0,this.numPlanes+=y}};function l(){c.value!==e&&(c.value=e,c.needsUpdate=n>0),t.numPlanes=n,t.numIntersection=0}function u(h,d,p,g){let x=h!==null?h.length:0,m=null;if(x!==0){if(m=c.value,g!==!0||m===null){let f=p+x*4,y=d.matrixWorldInverse;a.getNormalMatrix(y),(m===null||m.length<f)&&(m=new Float32Array(f));for(let b=0,v=p;b!==x;++b,v+=4)o.copy(h[b]).applyMatrix4(y,a),o.normal.toArray(m,v),m[v+3]=o.constant}c.value=m,c.needsUpdate=!0}return t.numPlanes=x,t.numIntersection=0,m}}function Fm(i){let t=new WeakMap;function e(o,a){return a===wo?o.mapping=Pi:a===To&&(o.mapping=Li),o}function n(o){if(o&&o.isTexture){let a=o.mapping;if(a===wo||a===To)if(t.has(o)){let c=t.get(o).texture;return e(c,o.mapping)}else{let c=o.image;if(c&&c.height>0){let l=new Qr(c.height);return l.fromEquirectangularTexture(i,o),t.set(o,l),o.addEventListener("dispose",s),e(l.texture,o.mapping)}else return null}}return o}function s(o){let a=o.target;a.removeEventListener("dispose",s);let c=t.get(a);c!==void 0&&(t.delete(a),c.dispose())}function r(){t=new WeakMap}return{get:n,dispose:r}}var gs=4,Dh=[.125,.215,.35,.446,.526,.582],Oi=20,Rc=new mo,Uh=new Yt,Ic=null,Pc=0,Lc=0,Dc=!1,Ni=(1+Math.sqrt(5))/2,ms=1/Ni,Fh=[new H(-Ni,ms,0),new H(Ni,ms,0),new H(-ms,0,Ni),new H(ms,0,Ni),new H(0,Ni,-ms),new H(0,Ni,ms),new H(-1,1,-1),new H(1,1,-1),new H(-1,1,1),new H(1,1,1)],Nm=new H,ua=class{constructor(t){this._renderer=t,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(t,e=0,n=.1,s=100,r={}){let{size:o=256,position:a=Nm}=r;Ic=this._renderer.getRenderTarget(),Pc=this._renderer.getActiveCubeFace(),Lc=this._renderer.getActiveMipmapLevel(),Dc=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(o);let c=this._allocateTargets();return c.depthBuffer=!0,this._sceneToCubeUV(t,n,s,c,a),e>0&&this._blur(c,0,0,e),this._applyPMREM(c),this._cleanup(c),c}fromEquirectangular(t,e=null){return this._fromTexture(t,e)}fromCubemap(t,e=null){return this._fromTexture(t,e)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Bh(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Oh(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(t){this._lodMax=Math.floor(Math.log2(t)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let t=0;t<this._lodPlanes.length;t++)this._lodPlanes[t].dispose()}_cleanup(t){this._renderer.setRenderTarget(Ic,Pc,Lc),this._renderer.xr.enabled=Dc,t.scissorTest=!1,la(t,0,0,t.width,t.height)}_fromTexture(t,e){t.mapping===Pi||t.mapping===Li?this._setSize(t.image.length===0?16:t.image[0].width||t.image[0].image.width):this._setSize(t.image.width/4),Ic=this._renderer.getRenderTarget(),Pc=this._renderer.getActiveCubeFace(),Lc=this._renderer.getActiveMipmapLevel(),Dc=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;let n=e||this._allocateTargets();return this._textureToCubeUV(t,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){let t=3*Math.max(this._cubeSize,112),e=4*this._cubeSize,n={magFilter:Ze,minFilter:Ze,generateMipmaps:!1,type:ds,format:xn,colorSpace:Ei,depthBuffer:!1},s=Nh(t,e,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==t||this._pingPongRenderTarget.height!==e){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=Nh(t,e,n);let{_lodMax:r}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=Om(r)),this._blurMaterial=Bm(r,t,e)}return s}_compileMaterial(t){let e=new Te(this._lodPlanes[0],t);this._renderer.compile(e,Rc)}_sceneToCubeUV(t,e,n,s,r){let c=new ke(90,1,e,n),l=[1,-1,1,1,1,1],u=[1,1,1,-1,-1,-1],h=this._renderer,d=h.autoClear,p=h.toneMapping;h.getClearColor(Uh),h.toneMapping=Xn,h.autoClear=!1,h.state.buffers.depth.getReversed()&&(h.setRenderTarget(s),h.clearDepth(),h.setRenderTarget(null));let x=new zs({name:"PMREM.Background",side:Ke,depthWrite:!1,depthTest:!1}),m=new Te(new cs,x),f=!1,y=t.background;y?y.isColor&&(x.color.copy(y),t.background=null,f=!0):(x.color.copy(Uh),f=!0);for(let b=0;b<6;b++){let v=b%3;v===0?(c.up.set(0,l[b],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x+u[b],r.y,r.z)):v===1?(c.up.set(0,0,l[b]),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y+u[b],r.z)):(c.up.set(0,l[b],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y,r.z+u[b]));let S=this._cubeSize;la(s,v*S,b>2?S:0,S,S),h.setRenderTarget(s),f&&h.render(m,c),h.render(t,c)}m.geometry.dispose(),m.material.dispose(),h.toneMapping=p,h.autoClear=d,t.background=y}_textureToCubeUV(t,e){let n=this._renderer,s=t.mapping===Pi||t.mapping===Li;s?(this._cubemapMaterial===null&&(this._cubemapMaterial=Bh()),this._cubemapMaterial.uniforms.flipEnvMap.value=t.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Oh());let r=s?this._cubemapMaterial:this._equirectMaterial,o=new Te(this._lodPlanes[0],r),a=r.uniforms;a.envMap.value=t;let c=this._cubeSize;la(e,0,0,3*c,2*c),n.setRenderTarget(e),n.render(o,Rc)}_applyPMREM(t){let e=this._renderer,n=e.autoClear;e.autoClear=!1;let s=this._lodPlanes.length;for(let r=1;r<s;r++){let o=Math.sqrt(this._sigmas[r]*this._sigmas[r]-this._sigmas[r-1]*this._sigmas[r-1]),a=Fh[(s-r-1)%Fh.length];this._blur(t,r-1,r,o,a)}e.autoClear=n}_blur(t,e,n,s,r){let o=this._pingPongRenderTarget;this._halfBlur(t,o,e,n,s,"latitudinal",r),this._halfBlur(o,t,n,n,s,"longitudinal",r)}_halfBlur(t,e,n,s,r,o,a){let c=this._renderer,l=this._blurMaterial;o!=="latitudinal"&&o!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");let u=3,h=new Te(this._lodPlanes[s],l),d=l.uniforms,p=this._sizeLods[n]-1,g=isFinite(r)?Math.PI/(2*p):2*Math.PI/(2*Oi-1),x=r/g,m=isFinite(r)?1+Math.floor(u*x):Oi;m>Oi&&console.warn(`sigmaRadians, ${r}, is too large and will clip, as it requested ${m} samples when the maximum is set to ${Oi}`);let f=[],y=0;for(let C=0;C<Oi;++C){let I=C/x,M=Math.exp(-I*I/2);f.push(M),C===0?y+=M:C<m&&(y+=2*M)}for(let C=0;C<f.length;C++)f[C]=f[C]/y;d.envMap.value=t.texture,d.samples.value=m,d.weights.value=f,d.latitudinal.value=o==="latitudinal",a&&(d.poleAxis.value=a);let{_lodMax:b}=this;d.dTheta.value=g,d.mipInt.value=b-n;let v=this._sizeLods[s],S=3*v*(s>b-gs?s-b+gs:0),w=4*(this._cubeSize-v);la(e,S,w,3*v,2*v),c.setRenderTarget(e),c.render(h,Rc)}};function Om(i){let t=[],e=[],n=[],s=i,r=i-gs+1+Dh.length;for(let o=0;o<r;o++){let a=Math.pow(2,s);e.push(a);let c=1/a;o>i-gs?c=Dh[o-i+gs-1]:o===0&&(c=0),n.push(c);let l=1/(a-2),u=-l,h=1+l,d=[u,u,h,u,h,h,u,u,h,h,u,h],p=6,g=6,x=3,m=2,f=1,y=new Float32Array(x*g*p),b=new Float32Array(m*g*p),v=new Float32Array(f*g*p);for(let w=0;w<p;w++){let C=w%3*2/3-1,I=w>2?0:-1,M=[C,I,0,C+2/3,I,0,C+2/3,I+1,0,C,I,0,C+2/3,I+1,0,C,I+1,0];y.set(M,x*g*w),b.set(d,m*g*w);let _=[w,w,w,w,w,w];v.set(_,f*g*w)}let S=new He;S.setAttribute("position",new tn(y,x)),S.setAttribute("uv",new tn(b,m)),S.setAttribute("faceIndex",new tn(v,f)),t.push(S),s>gs&&s--}return{lodPlanes:t,sizeLods:e,sigmas:n}}function Nh(i,t,e){let n=new En(i,t,e);return n.texture.mapping=Ks,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function la(i,t,e,n,s){i.viewport.set(t,e,n,s),i.scissor.set(t,e,n,s)}function Bm(i,t,e){let n=new Float32Array(Oi),s=new H(0,1,0);return new Jt({name:"SphericalGaussianBlur",defines:{n:Oi,CUBEUV_TEXEL_WIDTH:1/t,CUBEUV_TEXEL_HEIGHT:1/e,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:s}},vertexShader:Gc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:Wn,depthTest:!1,depthWrite:!1})}function Oh(){return new Jt({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:Gc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:Wn,depthTest:!1,depthWrite:!1})}function Bh(){return new Jt({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:Gc(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Wn,depthTest:!1,depthWrite:!1})}function Gc(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function zm(i){let t=new WeakMap,e=null;function n(a){if(a&&a.isTexture){let c=a.mapping,l=c===wo||c===To,u=c===Pi||c===Li;if(l||u){let h=t.get(a),d=h!==void 0?h.texture.pmremVersion:0;if(a.isRenderTargetTexture&&a.pmremVersion!==d)return e===null&&(e=new ua(i)),h=l?e.fromEquirectangular(a,h):e.fromCubemap(a,h),h.texture.pmremVersion=a.pmremVersion,t.set(a,h),h.texture;if(h!==void 0)return h.texture;{let p=a.image;return l&&p&&p.height>0||u&&p&&s(p)?(e===null&&(e=new ua(i)),h=l?e.fromEquirectangular(a):e.fromCubemap(a),h.texture.pmremVersion=a.pmremVersion,t.set(a,h),a.addEventListener("dispose",r),h.texture):null}}}return a}function s(a){let c=0,l=6;for(let u=0;u<l;u++)a[u]!==void 0&&c++;return c===l}function r(a){let c=a.target;c.removeEventListener("dispose",r);let l=t.get(c);l!==void 0&&(t.delete(c),l.dispose())}function o(){t=new WeakMap,e!==null&&(e.dispose(),e=null)}return{get:n,dispose:o}}function km(i){let t={};function e(n){if(t[n]!==void 0)return t[n];let s;switch(n){case"WEBGL_depth_texture":s=i.getExtension("WEBGL_depth_texture")||i.getExtension("MOZ_WEBGL_depth_texture")||i.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":s=i.getExtension("EXT_texture_filter_anisotropic")||i.getExtension("MOZ_EXT_texture_filter_anisotropic")||i.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":s=i.getExtension("WEBGL_compressed_texture_s3tc")||i.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":s=i.getExtension("WEBGL_compressed_texture_pvrtc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:s=i.getExtension(n)}return t[n]=s,s}return{has:function(n){return e(n)!==null},init:function(){e("EXT_color_buffer_float"),e("WEBGL_clip_cull_distance"),e("OES_texture_float_linear"),e("EXT_color_buffer_half_float"),e("WEBGL_multisampled_render_to_texture"),e("WEBGL_render_shared_exponent")},get:function(n){let s=e(n);return s===null&&os("THREE.WebGLRenderer: "+n+" extension not supported."),s}}}function Vm(i,t,e,n){let s={},r=new WeakMap;function o(h){let d=h.target;d.index!==null&&t.remove(d.index);for(let g in d.attributes)t.remove(d.attributes[g]);d.removeEventListener("dispose",o),delete s[d.id];let p=r.get(d);p&&(t.remove(p),r.delete(d)),n.releaseStatesOfGeometry(d),d.isInstancedBufferGeometry===!0&&delete d._maxInstanceCount,e.memory.geometries--}function a(h,d){return s[d.id]===!0||(d.addEventListener("dispose",o),s[d.id]=!0,e.memory.geometries++),d}function c(h){let d=h.attributes;for(let p in d)t.update(d[p],i.ARRAY_BUFFER)}function l(h){let d=[],p=h.index,g=h.attributes.position,x=0;if(p!==null){let y=p.array;x=p.version;for(let b=0,v=y.length;b<v;b+=3){let S=y[b+0],w=y[b+1],C=y[b+2];d.push(S,w,w,C,C,S)}}else if(g!==void 0){let y=g.array;x=g.version;for(let b=0,v=y.length/3-1;b<v;b+=3){let S=b+0,w=b+1,C=b+2;d.push(S,w,w,C,C,S)}}else return;let m=new(Sc(d)?Vs:ks)(d,1);m.version=x;let f=r.get(h);f&&t.remove(f),r.set(h,m)}function u(h){let d=r.get(h);if(d){let p=h.index;p!==null&&d.version<p.version&&l(h)}else l(h);return r.get(h)}return{get:a,update:c,getWireframeAttribute:u}}function Hm(i,t,e){let n;function s(d){n=d}let r,o;function a(d){r=d.type,o=d.bytesPerElement}function c(d,p){i.drawElements(n,p,r,d*o),e.update(p,n,1)}function l(d,p,g){g!==0&&(i.drawElementsInstanced(n,p,r,d*o,g),e.update(p,n,g))}function u(d,p,g){if(g===0)return;t.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,p,0,r,d,0,g);let m=0;for(let f=0;f<g;f++)m+=p[f];e.update(m,n,1)}function h(d,p,g,x){if(g===0)return;let m=t.get("WEBGL_multi_draw");if(m===null)for(let f=0;f<d.length;f++)l(d[f]/o,p[f],x[f]);else{m.multiDrawElementsInstancedWEBGL(n,p,0,r,d,0,x,0,g);let f=0;for(let y=0;y<g;y++)f+=p[y]*x[y];e.update(f,n,1)}}this.setMode=s,this.setIndex=a,this.render=c,this.renderInstances=l,this.renderMultiDraw=u,this.renderMultiDrawInstances=h}function Gm(i){let t={geometries:0,textures:0},e={frame:0,calls:0,triangles:0,points:0,lines:0};function n(r,o,a){switch(e.calls++,o){case i.TRIANGLES:e.triangles+=a*(r/3);break;case i.LINES:e.lines+=a*(r/2);break;case i.LINE_STRIP:e.lines+=a*(r-1);break;case i.LINE_LOOP:e.lines+=a*r;break;case i.POINTS:e.points+=a*r;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",o);break}}function s(){e.calls=0,e.triangles=0,e.points=0,e.lines=0}return{memory:t,render:e,programs:null,autoReset:!0,reset:s,update:n}}function Wm(i,t,e){let n=new WeakMap,s=new ue;function r(o,a,c){let l=o.morphTargetInfluences,u=a.morphAttributes.position||a.morphAttributes.normal||a.morphAttributes.color,h=u!==void 0?u.length:0,d=n.get(a);if(d===void 0||d.count!==h){let M=function(){C.dispose(),n.delete(a),a.removeEventListener("dispose",M)};d!==void 0&&d.texture.dispose();let p=a.morphAttributes.position!==void 0,g=a.morphAttributes.normal!==void 0,x=a.morphAttributes.color!==void 0,m=a.morphAttributes.position||[],f=a.morphAttributes.normal||[],y=a.morphAttributes.color||[],b=0;p===!0&&(b=1),g===!0&&(b=2),x===!0&&(b=3);let v=a.attributes.position.count*b,S=1;v>t.maxTextureSize&&(S=Math.ceil(v/t.maxTextureSize),v=t.maxTextureSize);let w=new Float32Array(v*S*4*h),C=new Ns(w,v,S,h);C.type=bn,C.needsUpdate=!0;let I=b*4;for(let _=0;_<h;_++){let E=m[_],R=f[_],U=y[_],F=v*S*4*_;for(let O=0;O<E.count;O++){let L=O*I;p===!0&&(s.fromBufferAttribute(E,O),w[F+L+0]=s.x,w[F+L+1]=s.y,w[F+L+2]=s.z,w[F+L+3]=0),g===!0&&(s.fromBufferAttribute(R,O),w[F+L+4]=s.x,w[F+L+5]=s.y,w[F+L+6]=s.z,w[F+L+7]=0),x===!0&&(s.fromBufferAttribute(U,O),w[F+L+8]=s.x,w[F+L+9]=s.y,w[F+L+10]=s.z,w[F+L+11]=U.itemSize===4?s.w:1)}}d={count:h,texture:C,size:new $t(v,S)},n.set(a,d),a.addEventListener("dispose",M)}if(o.isInstancedMesh===!0&&o.morphTexture!==null)c.getUniforms().setValue(i,"morphTexture",o.morphTexture,e);else{let p=0;for(let x=0;x<l.length;x++)p+=l[x];let g=a.morphTargetsRelative?1:1-p;c.getUniforms().setValue(i,"morphTargetBaseInfluence",g),c.getUniforms().setValue(i,"morphTargetInfluences",l)}c.getUniforms().setValue(i,"morphTargetsTexture",d.texture,e),c.getUniforms().setValue(i,"morphTargetsTextureSize",d.size)}return{update:r}}function Xm(i,t,e,n){let s=new WeakMap;function r(c){let l=n.render.frame,u=c.geometry,h=t.get(c,u);if(s.get(h)!==l&&(t.update(h),s.set(h,l)),c.isInstancedMesh&&(c.hasEventListener("dispose",a)===!1&&c.addEventListener("dispose",a),s.get(c)!==l&&(e.update(c.instanceMatrix,i.ARRAY_BUFFER),c.instanceColor!==null&&e.update(c.instanceColor,i.ARRAY_BUFFER),s.set(c,l))),c.isSkinnedMesh){let d=c.skeleton;s.get(d)!==l&&(d.update(),s.set(d,l))}return h}function o(){s=new WeakMap}function a(c){let l=c.target;l.removeEventListener("dispose",a),e.remove(l.instanceMatrix),l.instanceColor!==null&&e.remove(l.instanceColor)}return{update:r,dispose:o}}var iu=new $e,zh=new Ys(1,1),su=new Ns,ru=new Kr,ou=new Gs,kh=[],Vh=[],Hh=new Float32Array(16),Gh=new Float32Array(9),Wh=new Float32Array(4);function vs(i,t,e){let n=i[0];if(n<=0||n>0)return i;let s=t*e,r=kh[s];if(r===void 0&&(r=new Float32Array(s),kh[s]=r),t!==0){n.toArray(r,0);for(let o=1,a=0;o!==t;++o)a+=e,i[o].toArray(r,a)}return r}function Pe(i,t){if(i.length!==t.length)return!1;for(let e=0,n=i.length;e<n;e++)if(i[e]!==t[e])return!1;return!0}function Le(i,t){for(let e=0,n=t.length;e<n;e++)i[e]=t[e]}function fa(i,t){let e=Vh[t];e===void 0&&(e=new Int32Array(t),Vh[t]=e);for(let n=0;n!==t;++n)e[n]=i.allocateTextureUnit();return e}function qm(i,t){let e=this.cache;e[0]!==t&&(i.uniform1f(this.addr,t),e[0]=t)}function Ym(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2f(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Pe(e,t))return;i.uniform2fv(this.addr,t),Le(e,t)}}function Zm(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3f(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else if(t.r!==void 0)(e[0]!==t.r||e[1]!==t.g||e[2]!==t.b)&&(i.uniform3f(this.addr,t.r,t.g,t.b),e[0]=t.r,e[1]=t.g,e[2]=t.b);else{if(Pe(e,t))return;i.uniform3fv(this.addr,t),Le(e,t)}}function $m(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4f(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Pe(e,t))return;i.uniform4fv(this.addr,t),Le(e,t)}}function Jm(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(Pe(e,t))return;i.uniformMatrix2fv(this.addr,!1,t),Le(e,t)}else{if(Pe(e,n))return;Wh.set(n),i.uniformMatrix2fv(this.addr,!1,Wh),Le(e,n)}}function Km(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(Pe(e,t))return;i.uniformMatrix3fv(this.addr,!1,t),Le(e,t)}else{if(Pe(e,n))return;Gh.set(n),i.uniformMatrix3fv(this.addr,!1,Gh),Le(e,n)}}function jm(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(Pe(e,t))return;i.uniformMatrix4fv(this.addr,!1,t),Le(e,t)}else{if(Pe(e,n))return;Hh.set(n),i.uniformMatrix4fv(this.addr,!1,Hh),Le(e,n)}}function Qm(i,t){let e=this.cache;e[0]!==t&&(i.uniform1i(this.addr,t),e[0]=t)}function t0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2i(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Pe(e,t))return;i.uniform2iv(this.addr,t),Le(e,t)}}function e0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3i(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(Pe(e,t))return;i.uniform3iv(this.addr,t),Le(e,t)}}function n0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4i(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Pe(e,t))return;i.uniform4iv(this.addr,t),Le(e,t)}}function i0(i,t){let e=this.cache;e[0]!==t&&(i.uniform1ui(this.addr,t),e[0]=t)}function s0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2ui(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Pe(e,t))return;i.uniform2uiv(this.addr,t),Le(e,t)}}function r0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3ui(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(Pe(e,t))return;i.uniform3uiv(this.addr,t),Le(e,t)}}function o0(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4ui(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Pe(e,t))return;i.uniform4uiv(this.addr,t),Le(e,t)}}function a0(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s);let r;this.type===i.SAMPLER_2D_SHADOW?(zh.compareFunction=Mc,r=zh):r=iu,e.setTexture2D(t||r,s)}function c0(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture3D(t||ru,s)}function l0(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTextureCube(t||ou,s)}function h0(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture2DArray(t||su,s)}function u0(i){switch(i){case 5126:return qm;case 35664:return Ym;case 35665:return Zm;case 35666:return $m;case 35674:return Jm;case 35675:return Km;case 35676:return jm;case 5124:case 35670:return Qm;case 35667:case 35671:return t0;case 35668:case 35672:return e0;case 35669:case 35673:return n0;case 5125:return i0;case 36294:return s0;case 36295:return r0;case 36296:return o0;case 35678:case 36198:case 36298:case 36306:case 35682:return a0;case 35679:case 36299:case 36307:return c0;case 35680:case 36300:case 36308:case 36293:return l0;case 36289:case 36303:case 36311:case 36292:return h0}}function d0(i,t){i.uniform1fv(this.addr,t)}function f0(i,t){let e=vs(t,this.size,2);i.uniform2fv(this.addr,e)}function p0(i,t){let e=vs(t,this.size,3);i.uniform3fv(this.addr,e)}function m0(i,t){let e=vs(t,this.size,4);i.uniform4fv(this.addr,e)}function g0(i,t){let e=vs(t,this.size,4);i.uniformMatrix2fv(this.addr,!1,e)}function x0(i,t){let e=vs(t,this.size,9);i.uniformMatrix3fv(this.addr,!1,e)}function v0(i,t){let e=vs(t,this.size,16);i.uniformMatrix4fv(this.addr,!1,e)}function _0(i,t){i.uniform1iv(this.addr,t)}function y0(i,t){i.uniform2iv(this.addr,t)}function M0(i,t){i.uniform3iv(this.addr,t)}function b0(i,t){i.uniform4iv(this.addr,t)}function S0(i,t){i.uniform1uiv(this.addr,t)}function w0(i,t){i.uniform2uiv(this.addr,t)}function T0(i,t){i.uniform3uiv(this.addr,t)}function E0(i,t){i.uniform4uiv(this.addr,t)}function A0(i,t,e){let n=this.cache,s=t.length,r=fa(e,s);Pe(n,r)||(i.uniform1iv(this.addr,r),Le(n,r));for(let o=0;o!==s;++o)e.setTexture2D(t[o]||iu,r[o])}function C0(i,t,e){let n=this.cache,s=t.length,r=fa(e,s);Pe(n,r)||(i.uniform1iv(this.addr,r),Le(n,r));for(let o=0;o!==s;++o)e.setTexture3D(t[o]||ru,r[o])}function R0(i,t,e){let n=this.cache,s=t.length,r=fa(e,s);Pe(n,r)||(i.uniform1iv(this.addr,r),Le(n,r));for(let o=0;o!==s;++o)e.setTextureCube(t[o]||ou,r[o])}function I0(i,t,e){let n=this.cache,s=t.length,r=fa(e,s);Pe(n,r)||(i.uniform1iv(this.addr,r),Le(n,r));for(let o=0;o!==s;++o)e.setTexture2DArray(t[o]||su,r[o])}function P0(i){switch(i){case 5126:return d0;case 35664:return f0;case 35665:return p0;case 35666:return m0;case 35674:return g0;case 35675:return x0;case 35676:return v0;case 5124:case 35670:return _0;case 35667:case 35671:return y0;case 35668:case 35672:return M0;case 35669:case 35673:return b0;case 5125:return S0;case 36294:return w0;case 36295:return T0;case 36296:return E0;case 35678:case 36198:case 36298:case 36306:case 35682:return A0;case 35679:case 36299:case 36307:return C0;case 35680:case 36300:case 36308:case 36293:return R0;case 36289:case 36303:case 36311:case 36292:return I0}}var Fc=class{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.setValue=u0(e.type)}},Nc=class{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.size=e.size,this.setValue=P0(e.type)}},Oc=class{constructor(t){this.id=t,this.seq=[],this.map={}}setValue(t,e,n){let s=this.seq;for(let r=0,o=s.length;r!==o;++r){let a=s[r];a.setValue(t,e[a.id],n)}}},Uc=/(\w+)(\])?(\[|\.)?/g;function Xh(i,t){i.seq.push(t),i.map[t.id]=t}function L0(i,t,e){let n=i.name,s=n.length;for(Uc.lastIndex=0;;){let r=Uc.exec(n),o=Uc.lastIndex,a=r[1],c=r[2]==="]",l=r[3];if(c&&(a=a|0),l===void 0||l==="["&&o+2===s){Xh(e,l===void 0?new Fc(a,i,t):new Nc(a,i,t));break}else{let h=e.map[a];h===void 0&&(h=new Oc(a),Xh(e,h)),e=h}}}var xs=class{constructor(t,e){this.seq=[],this.map={};let n=t.getProgramParameter(e,t.ACTIVE_UNIFORMS);for(let s=0;s<n;++s){let r=t.getActiveUniform(e,s),o=t.getUniformLocation(e,r.name);L0(r,o,this)}}setValue(t,e,n,s){let r=this.map[e];r!==void 0&&r.setValue(t,n,s)}setOptional(t,e,n){let s=e[n];s!==void 0&&this.setValue(t,n,s)}static upload(t,e,n,s){for(let r=0,o=e.length;r!==o;++r){let a=e[r],c=n[a.id];c.needsUpdate!==!1&&a.setValue(t,c.value,s)}}static seqWithValue(t,e){let n=[];for(let s=0,r=t.length;s!==r;++s){let o=t[s];o.id in e&&n.push(o)}return n}};function qh(i,t,e){let n=i.createShader(t);return i.shaderSource(n,e),i.compileShader(n),n}var D0=37297,U0=0;function F0(i,t){let e=i.split(`
`),n=[],s=Math.max(t-6,0),r=Math.min(t+6,e.length);for(let o=s;o<r;o++){let a=o+1;n.push(`${a===t?">":" "} ${a}: ${e[o]}`)}return n.join(`
`)}var Yh=new Gt;function N0(i){Qt._getMatrix(Yh,Qt.workingColorSpace,i);let t=`mat3( ${Yh.elements.map(e=>e.toFixed(4))} )`;switch(Qt.getTransfer(i)){case Ds:return[t,"LinearTransferOETF"];case ae:return[t,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",i),[t,"LinearTransferOETF"]}}function Zh(i,t,e){let n=i.getShaderParameter(t,i.COMPILE_STATUS),r=(i.getShaderInfoLog(t)||"").trim();if(n&&r==="")return"";let o=/ERROR: 0:(\d+)/.exec(r);if(o){let a=parseInt(o[1]);return e.toUpperCase()+`

`+r+`

`+F0(i.getShaderSource(t),a)}else return r}function O0(i,t){let e=N0(t);return[`vec4 ${i}( vec4 value ) {`,`	return ${e[1]}( vec4( value.rgb * ${e[0]}, value.a ) );`,"}"].join(`
`)}function B0(i,t){let e;switch(t){case lh:e="Linear";break;case hh:e="Reinhard";break;case uh:e="Cineon";break;case dh:e="ACESFilmic";break;case ph:e="AgX";break;case mh:e="Neutral";break;case fh:e="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",t),e="Linear"}return"vec3 "+i+"( vec3 color ) { return "+e+"ToneMapping( color ); }"}var ha=new H;function z0(){Qt.getLuminanceCoefficients(ha);let i=ha.x.toFixed(4),t=ha.y.toFixed(4),e=ha.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${i}, ${t}, ${e} );`,"	return dot( weights, rgb );","}"].join(`
`)}function k0(i){return[i.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",i.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(sr).join(`
`)}function V0(i){let t=[];for(let e in i){let n=i[e];n!==!1&&t.push("#define "+e+" "+n)}return t.join(`
`)}function H0(i,t){let e={},n=i.getProgramParameter(t,i.ACTIVE_ATTRIBUTES);for(let s=0;s<n;s++){let r=i.getActiveAttrib(t,s),o=r.name,a=1;r.type===i.FLOAT_MAT2&&(a=2),r.type===i.FLOAT_MAT3&&(a=3),r.type===i.FLOAT_MAT4&&(a=4),e[o]={type:r.type,location:i.getAttribLocation(t,o),locationSize:a}}return e}function sr(i){return i!==""}function $h(i,t){let e=t.numSpotLightShadows+t.numSpotLightMaps-t.numSpotLightShadowsWithMaps;return i.replace(/NUM_DIR_LIGHTS/g,t.numDirLights).replace(/NUM_SPOT_LIGHTS/g,t.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,t.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,e).replace(/NUM_RECT_AREA_LIGHTS/g,t.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,t.numPointLights).replace(/NUM_HEMI_LIGHTS/g,t.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,t.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,t.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,t.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,t.numPointLightShadows)}function Jh(i,t){return i.replace(/NUM_CLIPPING_PLANES/g,t.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,t.numClippingPlanes-t.numClipIntersection)}var G0=/^[ \t]*#include +<([\w\d./]+)>/gm;function Bc(i){return i.replace(G0,X0)}var W0=new Map;function X0(i,t){let e=qt[t];if(e===void 0){let n=W0.get(t);if(n!==void 0)e=qt[n],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',t,n);else throw new Error("Can not resolve #include <"+t+">")}return Bc(e)}var q0=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Kh(i){return i.replace(q0,Y0)}function Y0(i,t,e,n){let s="";for(let r=parseInt(t);r<parseInt(e);r++)s+=n.replace(/\[\s*i\s*\]/g,"[ "+r+" ]").replace(/UNROLLED_LOOP_INDEX/g,r);return s}function jh(i){let t=`precision ${i.precision} float;
	precision ${i.precision} int;
	precision ${i.precision} sampler2D;
	precision ${i.precision} samplerCube;
	precision ${i.precision} sampler3D;
	precision ${i.precision} sampler2DArray;
	precision ${i.precision} sampler2DShadow;
	precision ${i.precision} samplerCubeShadow;
	precision ${i.precision} sampler2DArrayShadow;
	precision ${i.precision} isampler2D;
	precision ${i.precision} isampler3D;
	precision ${i.precision} isamplerCube;
	precision ${i.precision} isampler2DArray;
	precision ${i.precision} usampler2D;
	precision ${i.precision} usampler3D;
	precision ${i.precision} usamplerCube;
	precision ${i.precision} usampler2DArray;
	`;return i.precision==="highp"?t+=`
#define HIGH_PRECISION`:i.precision==="mediump"?t+=`
#define MEDIUM_PRECISION`:i.precision==="lowp"&&(t+=`
#define LOW_PRECISION`),t}function Z0(i){let t="SHADOWMAP_TYPE_BASIC";return i.shadowMapType===lc?t="SHADOWMAP_TYPE_PCF":i.shadowMapType===Hl?t="SHADOWMAP_TYPE_PCF_SOFT":i.shadowMapType===Rn&&(t="SHADOWMAP_TYPE_VSM"),t}function $0(i){let t="ENVMAP_TYPE_CUBE";if(i.envMap)switch(i.envMapMode){case Pi:case Li:t="ENVMAP_TYPE_CUBE";break;case Ks:t="ENVMAP_TYPE_CUBE_UV";break}return t}function J0(i){let t="ENVMAP_MODE_REFLECTION";return i.envMap&&i.envMapMode===Li&&(t="ENVMAP_MODE_REFRACTION"),t}function K0(i){let t="ENVMAP_BLENDING_NONE";if(i.envMap)switch(i.combine){case dc:t="ENVMAP_BLENDING_MULTIPLY";break;case ah:t="ENVMAP_BLENDING_MIX";break;case ch:t="ENVMAP_BLENDING_ADD";break}return t}function j0(i){let t=i.envMapCubeUVHeight;if(t===null)return null;let e=Math.log2(t)-2,n=1/t;return{texelWidth:1/(3*Math.max(Math.pow(2,e),112)),texelHeight:n,maxMip:e}}function Q0(i,t,e,n){let s=i.getContext(),r=e.defines,o=e.vertexShader,a=e.fragmentShader,c=Z0(e),l=$0(e),u=J0(e),h=K0(e),d=j0(e),p=k0(e),g=V0(r),x=s.createProgram(),m,f,y=e.glslVersion?"#version "+e.glslVersion+`
`:"";e.isRawShaderMaterial?(m=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g].filter(sr).join(`
`),m.length>0&&(m+=`
`),f=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g].filter(sr).join(`
`),f.length>0&&(f+=`
`)):(m=[jh(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g,e.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",e.batching?"#define USE_BATCHING":"",e.batchingColor?"#define USE_BATCHING_COLOR":"",e.instancing?"#define USE_INSTANCING":"",e.instancingColor?"#define USE_INSTANCING_COLOR":"",e.instancingMorph?"#define USE_INSTANCING_MORPH":"",e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.map?"#define USE_MAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+u:"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.displacementMap?"#define USE_DISPLACEMENTMAP":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.mapUv?"#define MAP_UV "+e.mapUv:"",e.alphaMapUv?"#define ALPHAMAP_UV "+e.alphaMapUv:"",e.lightMapUv?"#define LIGHTMAP_UV "+e.lightMapUv:"",e.aoMapUv?"#define AOMAP_UV "+e.aoMapUv:"",e.emissiveMapUv?"#define EMISSIVEMAP_UV "+e.emissiveMapUv:"",e.bumpMapUv?"#define BUMPMAP_UV "+e.bumpMapUv:"",e.normalMapUv?"#define NORMALMAP_UV "+e.normalMapUv:"",e.displacementMapUv?"#define DISPLACEMENTMAP_UV "+e.displacementMapUv:"",e.metalnessMapUv?"#define METALNESSMAP_UV "+e.metalnessMapUv:"",e.roughnessMapUv?"#define ROUGHNESSMAP_UV "+e.roughnessMapUv:"",e.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+e.anisotropyMapUv:"",e.clearcoatMapUv?"#define CLEARCOATMAP_UV "+e.clearcoatMapUv:"",e.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+e.clearcoatNormalMapUv:"",e.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+e.clearcoatRoughnessMapUv:"",e.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+e.iridescenceMapUv:"",e.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+e.iridescenceThicknessMapUv:"",e.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+e.sheenColorMapUv:"",e.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+e.sheenRoughnessMapUv:"",e.specularMapUv?"#define SPECULARMAP_UV "+e.specularMapUv:"",e.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+e.specularColorMapUv:"",e.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+e.specularIntensityMapUv:"",e.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+e.transmissionMapUv:"",e.thicknessMapUv?"#define THICKNESSMAP_UV "+e.thicknessMapUv:"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors?"#define USE_COLOR":"",e.vertexAlphas?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.flatShading?"#define FLAT_SHADED":"",e.skinning?"#define USE_SKINNING":"",e.morphTargets?"#define USE_MORPHTARGETS":"",e.morphNormals&&e.flatShading===!1?"#define USE_MORPHNORMALS":"",e.morphColors?"#define USE_MORPHCOLORS":"",e.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+e.morphTextureStride:"",e.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+e.morphTargetsCount:"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+c:"",e.sizeAttenuation?"#define USE_SIZEATTENUATION":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(sr).join(`
`),f=[jh(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g,e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",e.map?"#define USE_MAP":"",e.matcap?"#define USE_MATCAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+l:"",e.envMap?"#define "+u:"",e.envMap?"#define "+h:"",d?"#define CUBEUV_TEXEL_WIDTH "+d.texelWidth:"",d?"#define CUBEUV_TEXEL_HEIGHT "+d.texelHeight:"",d?"#define CUBEUV_MAX_MIP "+d.maxMip+".0":"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoat?"#define USE_CLEARCOAT":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.dispersion?"#define USE_DISPERSION":"",e.iridescence?"#define USE_IRIDESCENCE":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaTest?"#define USE_ALPHATEST":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.sheen?"#define USE_SHEEN":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors||e.instancingColor||e.batchingColor?"#define USE_COLOR":"",e.vertexAlphas?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.gradientMap?"#define USE_GRADIENTMAP":"",e.flatShading?"#define FLAT_SHADED":"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+c:"",e.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",e.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",e.toneMapping!==Xn?"#define TONE_MAPPING":"",e.toneMapping!==Xn?qt.tonemapping_pars_fragment:"",e.toneMapping!==Xn?B0("toneMapping",e.toneMapping):"",e.dithering?"#define DITHERING":"",e.opaque?"#define OPAQUE":"",qt.colorspace_pars_fragment,O0("linearToOutputTexel",e.outputColorSpace),z0(),e.useDepthPacking?"#define DEPTH_PACKING "+e.depthPacking:"",`
`].filter(sr).join(`
`)),o=Bc(o),o=$h(o,e),o=Jh(o,e),a=Bc(a),a=$h(a,e),a=Jh(a,e),o=Kh(o),a=Kh(a),e.isRawShaderMaterial!==!0&&(y=`#version 300 es
`,m=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+m,f=["#define varying in",e.glslVersion===bc?"":"layout(location = 0) out highp vec4 pc_fragColor;",e.glslVersion===bc?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+f);let b=y+m+o,v=y+f+a,S=qh(s,s.VERTEX_SHADER,b),w=qh(s,s.FRAGMENT_SHADER,v);s.attachShader(x,S),s.attachShader(x,w),e.index0AttributeName!==void 0?s.bindAttribLocation(x,0,e.index0AttributeName):e.morphTargets===!0&&s.bindAttribLocation(x,0,"position"),s.linkProgram(x);function C(E){if(i.debug.checkShaderErrors){let R=s.getProgramInfoLog(x)||"",U=s.getShaderInfoLog(S)||"",F=s.getShaderInfoLog(w)||"",O=R.trim(),L=U.trim(),z=F.trim(),N=!0,Y=!0;if(s.getProgramParameter(x,s.LINK_STATUS)===!1)if(N=!1,typeof i.debug.onShaderError=="function")i.debug.onShaderError(s,x,S,w);else{let j=Zh(s,S,"vertex"),Z=Zh(s,w,"fragment");console.error("THREE.WebGLProgram: Shader Error "+s.getError()+" - VALIDATE_STATUS "+s.getProgramParameter(x,s.VALIDATE_STATUS)+`

Material Name: `+E.name+`
Material Type: `+E.type+`

Program Info Log: `+O+`
`+j+`
`+Z)}else O!==""?console.warn("THREE.WebGLProgram: Program Info Log:",O):(L===""||z==="")&&(Y=!1);Y&&(E.diagnostics={runnable:N,programLog:O,vertexShader:{log:L,prefix:m},fragmentShader:{log:z,prefix:f}})}s.deleteShader(S),s.deleteShader(w),I=new xs(s,x),M=H0(s,x)}let I;this.getUniforms=function(){return I===void 0&&C(this),I};let M;this.getAttributes=function(){return M===void 0&&C(this),M};let _=e.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return _===!1&&(_=s.getProgramParameter(x,D0)),_},this.destroy=function(){n.releaseStatesOfProgram(this),s.deleteProgram(x),this.program=void 0},this.type=e.shaderType,this.name=e.shaderName,this.id=U0++,this.cacheKey=t,this.usedTimes=1,this.program=x,this.vertexShader=S,this.fragmentShader=w,this}var tg=0,zc=class{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(t){let e=t.vertexShader,n=t.fragmentShader,s=this._getShaderStage(e),r=this._getShaderStage(n),o=this._getShaderCacheForMaterial(t);return o.has(s)===!1&&(o.add(s),s.usedTimes++),o.has(r)===!1&&(o.add(r),r.usedTimes++),this}remove(t){let e=this.materialCache.get(t);for(let n of e)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(t),this}getVertexShaderID(t){return this._getShaderStage(t.vertexShader).id}getFragmentShaderID(t){return this._getShaderStage(t.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(t){let e=this.materialCache,n=e.get(t);return n===void 0&&(n=new Set,e.set(t,n)),n}_getShaderStage(t){let e=this.shaderCache,n=e.get(t);return n===void 0&&(n=new kc(t),e.set(t,n)),n}},kc=class{constructor(t){this.id=tg++,this.code=t,this.usedTimes=0}};function eg(i,t,e,n,s,r,o){let a=new Bs,c=new zc,l=new Set,u=[],h=s.logarithmicDepthBuffer,d=s.vertexTextures,p=s.precision,g={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function x(M){return l.add(M),M===0?"uv":`uv${M}`}function m(M,_,E,R,U){let F=R.fog,O=U.geometry,L=M.isMeshStandardMaterial?R.environment:null,z=(M.isMeshStandardMaterial?e:t).get(M.envMap||L),N=z&&z.mapping===Ks?z.image.height:null,Y=g[M.type];M.precision!==null&&(p=s.getMaxPrecision(M.precision),p!==M.precision&&console.warn("THREE.WebGLProgram.getParameters:",M.precision,"not supported, using",p,"instead."));let j=O.morphAttributes.position||O.morphAttributes.normal||O.morphAttributes.color,Z=j!==void 0?j.length:0,lt=0;O.morphAttributes.position!==void 0&&(lt=1),O.morphAttributes.normal!==void 0&&(lt=2),O.morphAttributes.color!==void 0&&(lt=3);let At,Ot,St,q;if(Y){let re=Pn[Y];At=re.vertexShader,Ot=re.fragmentShader}else At=M.vertexShader,Ot=M.fragmentShader,c.update(M),St=c.getVertexShaderID(M),q=c.getFragmentShaderID(M);let $=i.getRenderTarget(),at=i.state.buffers.depth.getReversed(),ht=U.isInstancedMesh===!0,dt=U.isBatchedMesh===!0,Pt=!!M.map,te=!!M.matcap,D=!!z,Wt=!!M.aoMap,Ut=!!M.lightMap,Ft=!!M.bumpMap,gt=!!M.normalMap,ne=!!M.displacementMap,yt=!!M.emissiveMap,Vt=!!M.metalnessMap,ve=!!M.roughnessMap,oe=M.anisotropy>0,P=M.clearcoat>0,T=M.dispersion>0,G=M.iridescence>0,K=M.sheen>0,et=M.transmission>0,J=oe&&!!M.anisotropyMap,Lt=P&&!!M.clearcoatMap,ct=P&&!!M.clearcoatNormalMap,Ct=P&&!!M.clearcoatRoughnessMap,Rt=G&&!!M.iridescenceMap,rt=G&&!!M.iridescenceThicknessMap,vt=K&&!!M.sheenColorMap,zt=K&&!!M.sheenRoughnessMap,It=!!M.specularMap,mt=!!M.specularColorMap,Xt=!!M.specularIntensityMap,B=et&&!!M.transmissionMap,ot=et&&!!M.thicknessMap,ut=!!M.gradientMap,bt=!!M.alphaMap,it=M.alphaTest>0,tt=!!M.alphaHash,Et=!!M.extensions,Ht=Xn;M.toneMapped&&($===null||$.isXRRenderTarget===!0)&&(Ht=i.toneMapping);let xe={shaderID:Y,shaderType:M.type,shaderName:M.name,vertexShader:At,fragmentShader:Ot,defines:M.defines,customVertexShaderID:St,customFragmentShaderID:q,isRawShaderMaterial:M.isRawShaderMaterial===!0,glslVersion:M.glslVersion,precision:p,batching:dt,batchingColor:dt&&U._colorsTexture!==null,instancing:ht,instancingColor:ht&&U.instanceColor!==null,instancingMorph:ht&&U.morphTexture!==null,supportsVertexTextures:d,outputColorSpace:$===null?i.outputColorSpace:$.isXRRenderTarget===!0?$.texture.colorSpace:Ei,alphaToCoverage:!!M.alphaToCoverage,map:Pt,matcap:te,envMap:D,envMapMode:D&&z.mapping,envMapCubeUVHeight:N,aoMap:Wt,lightMap:Ut,bumpMap:Ft,normalMap:gt,displacementMap:d&&ne,emissiveMap:yt,normalMapObjectSpace:gt&&M.normalMapType===yh,normalMapTangentSpace:gt&&M.normalMapType===_h,metalnessMap:Vt,roughnessMap:ve,anisotropy:oe,anisotropyMap:J,clearcoat:P,clearcoatMap:Lt,clearcoatNormalMap:ct,clearcoatRoughnessMap:Ct,dispersion:T,iridescence:G,iridescenceMap:Rt,iridescenceThicknessMap:rt,sheen:K,sheenColorMap:vt,sheenRoughnessMap:zt,specularMap:It,specularColorMap:mt,specularIntensityMap:Xt,transmission:et,transmissionMap:B,thicknessMap:ot,gradientMap:ut,opaque:M.transparent===!1&&M.blending===wi&&M.alphaToCoverage===!1,alphaMap:bt,alphaTest:it,alphaHash:tt,combine:M.combine,mapUv:Pt&&x(M.map.channel),aoMapUv:Wt&&x(M.aoMap.channel),lightMapUv:Ut&&x(M.lightMap.channel),bumpMapUv:Ft&&x(M.bumpMap.channel),normalMapUv:gt&&x(M.normalMap.channel),displacementMapUv:ne&&x(M.displacementMap.channel),emissiveMapUv:yt&&x(M.emissiveMap.channel),metalnessMapUv:Vt&&x(M.metalnessMap.channel),roughnessMapUv:ve&&x(M.roughnessMap.channel),anisotropyMapUv:J&&x(M.anisotropyMap.channel),clearcoatMapUv:Lt&&x(M.clearcoatMap.channel),clearcoatNormalMapUv:ct&&x(M.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Ct&&x(M.clearcoatRoughnessMap.channel),iridescenceMapUv:Rt&&x(M.iridescenceMap.channel),iridescenceThicknessMapUv:rt&&x(M.iridescenceThicknessMap.channel),sheenColorMapUv:vt&&x(M.sheenColorMap.channel),sheenRoughnessMapUv:zt&&x(M.sheenRoughnessMap.channel),specularMapUv:It&&x(M.specularMap.channel),specularColorMapUv:mt&&x(M.specularColorMap.channel),specularIntensityMapUv:Xt&&x(M.specularIntensityMap.channel),transmissionMapUv:B&&x(M.transmissionMap.channel),thicknessMapUv:ot&&x(M.thicknessMap.channel),alphaMapUv:bt&&x(M.alphaMap.channel),vertexTangents:!!O.attributes.tangent&&(gt||oe),vertexColors:M.vertexColors,vertexAlphas:M.vertexColors===!0&&!!O.attributes.color&&O.attributes.color.itemSize===4,pointsUvs:U.isPoints===!0&&!!O.attributes.uv&&(Pt||bt),fog:!!F,useFog:M.fog===!0,fogExp2:!!F&&F.isFogExp2,flatShading:M.flatShading===!0&&M.wireframe===!1,sizeAttenuation:M.sizeAttenuation===!0,logarithmicDepthBuffer:h,reversedDepthBuffer:at,skinning:U.isSkinnedMesh===!0,morphTargets:O.morphAttributes.position!==void 0,morphNormals:O.morphAttributes.normal!==void 0,morphColors:O.morphAttributes.color!==void 0,morphTargetsCount:Z,morphTextureStride:lt,numDirLights:_.directional.length,numPointLights:_.point.length,numSpotLights:_.spot.length,numSpotLightMaps:_.spotLightMap.length,numRectAreaLights:_.rectArea.length,numHemiLights:_.hemi.length,numDirLightShadows:_.directionalShadowMap.length,numPointLightShadows:_.pointShadowMap.length,numSpotLightShadows:_.spotShadowMap.length,numSpotLightShadowsWithMaps:_.numSpotLightShadowsWithMaps,numLightProbes:_.numLightProbes,numClippingPlanes:o.numPlanes,numClipIntersection:o.numIntersection,dithering:M.dithering,shadowMapEnabled:i.shadowMap.enabled&&E.length>0,shadowMapType:i.shadowMap.type,toneMapping:Ht,decodeVideoTexture:Pt&&M.map.isVideoTexture===!0&&Qt.getTransfer(M.map.colorSpace)===ae,decodeVideoTextureEmissive:yt&&M.emissiveMap.isVideoTexture===!0&&Qt.getTransfer(M.emissiveMap.colorSpace)===ae,premultipliedAlpha:M.premultipliedAlpha,doubleSided:M.side===de,flipSided:M.side===Ke,useDepthPacking:M.depthPacking>=0,depthPacking:M.depthPacking||0,index0AttributeName:M.index0AttributeName,extensionClipCullDistance:Et&&M.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Et&&M.extensions.multiDraw===!0||dt)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:M.customProgramCacheKey()};return xe.vertexUv1s=l.has(1),xe.vertexUv2s=l.has(2),xe.vertexUv3s=l.has(3),l.clear(),xe}function f(M){let _=[];if(M.shaderID?_.push(M.shaderID):(_.push(M.customVertexShaderID),_.push(M.customFragmentShaderID)),M.defines!==void 0)for(let E in M.defines)_.push(E),_.push(M.defines[E]);return M.isRawShaderMaterial===!1&&(y(_,M),b(_,M),_.push(i.outputColorSpace)),_.push(M.customProgramCacheKey),_.join()}function y(M,_){M.push(_.precision),M.push(_.outputColorSpace),M.push(_.envMapMode),M.push(_.envMapCubeUVHeight),M.push(_.mapUv),M.push(_.alphaMapUv),M.push(_.lightMapUv),M.push(_.aoMapUv),M.push(_.bumpMapUv),M.push(_.normalMapUv),M.push(_.displacementMapUv),M.push(_.emissiveMapUv),M.push(_.metalnessMapUv),M.push(_.roughnessMapUv),M.push(_.anisotropyMapUv),M.push(_.clearcoatMapUv),M.push(_.clearcoatNormalMapUv),M.push(_.clearcoatRoughnessMapUv),M.push(_.iridescenceMapUv),M.push(_.iridescenceThicknessMapUv),M.push(_.sheenColorMapUv),M.push(_.sheenRoughnessMapUv),M.push(_.specularMapUv),M.push(_.specularColorMapUv),M.push(_.specularIntensityMapUv),M.push(_.transmissionMapUv),M.push(_.thicknessMapUv),M.push(_.combine),M.push(_.fogExp2),M.push(_.sizeAttenuation),M.push(_.morphTargetsCount),M.push(_.morphAttributeCount),M.push(_.numDirLights),M.push(_.numPointLights),M.push(_.numSpotLights),M.push(_.numSpotLightMaps),M.push(_.numHemiLights),M.push(_.numRectAreaLights),M.push(_.numDirLightShadows),M.push(_.numPointLightShadows),M.push(_.numSpotLightShadows),M.push(_.numSpotLightShadowsWithMaps),M.push(_.numLightProbes),M.push(_.shadowMapType),M.push(_.toneMapping),M.push(_.numClippingPlanes),M.push(_.numClipIntersection),M.push(_.depthPacking)}function b(M,_){a.disableAll(),_.supportsVertexTextures&&a.enable(0),_.instancing&&a.enable(1),_.instancingColor&&a.enable(2),_.instancingMorph&&a.enable(3),_.matcap&&a.enable(4),_.envMap&&a.enable(5),_.normalMapObjectSpace&&a.enable(6),_.normalMapTangentSpace&&a.enable(7),_.clearcoat&&a.enable(8),_.iridescence&&a.enable(9),_.alphaTest&&a.enable(10),_.vertexColors&&a.enable(11),_.vertexAlphas&&a.enable(12),_.vertexUv1s&&a.enable(13),_.vertexUv2s&&a.enable(14),_.vertexUv3s&&a.enable(15),_.vertexTangents&&a.enable(16),_.anisotropy&&a.enable(17),_.alphaHash&&a.enable(18),_.batching&&a.enable(19),_.dispersion&&a.enable(20),_.batchingColor&&a.enable(21),_.gradientMap&&a.enable(22),M.push(a.mask),a.disableAll(),_.fog&&a.enable(0),_.useFog&&a.enable(1),_.flatShading&&a.enable(2),_.logarithmicDepthBuffer&&a.enable(3),_.reversedDepthBuffer&&a.enable(4),_.skinning&&a.enable(5),_.morphTargets&&a.enable(6),_.morphNormals&&a.enable(7),_.morphColors&&a.enable(8),_.premultipliedAlpha&&a.enable(9),_.shadowMapEnabled&&a.enable(10),_.doubleSided&&a.enable(11),_.flipSided&&a.enable(12),_.useDepthPacking&&a.enable(13),_.dithering&&a.enable(14),_.transmission&&a.enable(15),_.sheen&&a.enable(16),_.opaque&&a.enable(17),_.pointsUvs&&a.enable(18),_.decodeVideoTexture&&a.enable(19),_.decodeVideoTextureEmissive&&a.enable(20),_.alphaToCoverage&&a.enable(21),M.push(a.mask)}function v(M){let _=g[M.type],E;if(_){let R=Pn[_];E=Ph.clone(R.uniforms)}else E=M.uniforms;return E}function S(M,_){let E;for(let R=0,U=u.length;R<U;R++){let F=u[R];if(F.cacheKey===_){E=F,++E.usedTimes;break}}return E===void 0&&(E=new Q0(i,_,M,r),u.push(E)),E}function w(M){if(--M.usedTimes===0){let _=u.indexOf(M);u[_]=u[u.length-1],u.pop(),M.destroy()}}function C(M){c.remove(M)}function I(){c.dispose()}return{getParameters:m,getProgramCacheKey:f,getUniforms:v,acquireProgram:S,releaseProgram:w,releaseShaderCache:C,programs:u,dispose:I}}function ng(){let i=new WeakMap;function t(o){return i.has(o)}function e(o){let a=i.get(o);return a===void 0&&(a={},i.set(o,a)),a}function n(o){i.delete(o)}function s(o,a,c){i.get(o)[a]=c}function r(){i=new WeakMap}return{has:t,get:e,remove:n,update:s,dispose:r}}function ig(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.material.id!==t.material.id?i.material.id-t.material.id:i.z!==t.z?i.z-t.z:i.id-t.id}function Qh(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.z!==t.z?t.z-i.z:i.id-t.id}function tu(){let i=[],t=0,e=[],n=[],s=[];function r(){t=0,e.length=0,n.length=0,s.length=0}function o(h,d,p,g,x,m){let f=i[t];return f===void 0?(f={id:h.id,object:h,geometry:d,material:p,groupOrder:g,renderOrder:h.renderOrder,z:x,group:m},i[t]=f):(f.id=h.id,f.object=h,f.geometry=d,f.material=p,f.groupOrder=g,f.renderOrder=h.renderOrder,f.z=x,f.group=m),t++,f}function a(h,d,p,g,x,m){let f=o(h,d,p,g,x,m);p.transmission>0?n.push(f):p.transparent===!0?s.push(f):e.push(f)}function c(h,d,p,g,x,m){let f=o(h,d,p,g,x,m);p.transmission>0?n.unshift(f):p.transparent===!0?s.unshift(f):e.unshift(f)}function l(h,d){e.length>1&&e.sort(h||ig),n.length>1&&n.sort(d||Qh),s.length>1&&s.sort(d||Qh)}function u(){for(let h=t,d=i.length;h<d;h++){let p=i[h];if(p.id===null)break;p.id=null,p.object=null,p.geometry=null,p.material=null,p.group=null}}return{opaque:e,transmissive:n,transparent:s,init:r,push:a,unshift:c,finish:u,sort:l}}function sg(){let i=new WeakMap;function t(n,s){let r=i.get(n),o;return r===void 0?(o=new tu,i.set(n,[o])):s>=r.length?(o=new tu,r.push(o)):o=r[s],o}function e(){i=new WeakMap}return{get:t,dispose:e}}function rg(){let i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={direction:new H,color:new Yt};break;case"SpotLight":e={position:new H,direction:new H,color:new Yt,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":e={position:new H,color:new Yt,distance:0,decay:0};break;case"HemisphereLight":e={direction:new H,skyColor:new Yt,groundColor:new Yt};break;case"RectAreaLight":e={color:new Yt,position:new H,halfWidth:new H,halfHeight:new H};break}return i[t.id]=e,e}}}function og(){let i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new $t};break;case"SpotLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new $t};break;case"PointLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new $t,shadowCameraNear:1,shadowCameraFar:1e3};break}return i[t.id]=e,e}}}var ag=0;function cg(i,t){return(t.castShadow?2:0)-(i.castShadow?2:0)+(t.map?1:0)-(i.map?1:0)}function lg(i){let t=new rg,e=og(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let l=0;l<9;l++)n.probe.push(new H);let s=new H,r=new jt,o=new jt;function a(l){let u=0,h=0,d=0;for(let M=0;M<9;M++)n.probe[M].set(0,0,0);let p=0,g=0,x=0,m=0,f=0,y=0,b=0,v=0,S=0,w=0,C=0;l.sort(cg);for(let M=0,_=l.length;M<_;M++){let E=l[M],R=E.color,U=E.intensity,F=E.distance,O=E.shadow&&E.shadow.map?E.shadow.map.texture:null;if(E.isAmbientLight)u+=R.r*U,h+=R.g*U,d+=R.b*U;else if(E.isLightProbe){for(let L=0;L<9;L++)n.probe[L].addScaledVector(E.sh.coefficients[L],U);C++}else if(E.isDirectionalLight){let L=t.get(E);if(L.color.copy(E.color).multiplyScalar(E.intensity),E.castShadow){let z=E.shadow,N=e.get(E);N.shadowIntensity=z.intensity,N.shadowBias=z.bias,N.shadowNormalBias=z.normalBias,N.shadowRadius=z.radius,N.shadowMapSize=z.mapSize,n.directionalShadow[p]=N,n.directionalShadowMap[p]=O,n.directionalShadowMatrix[p]=E.shadow.matrix,y++}n.directional[p]=L,p++}else if(E.isSpotLight){let L=t.get(E);L.position.setFromMatrixPosition(E.matrixWorld),L.color.copy(R).multiplyScalar(U),L.distance=F,L.coneCos=Math.cos(E.angle),L.penumbraCos=Math.cos(E.angle*(1-E.penumbra)),L.decay=E.decay,n.spot[x]=L;let z=E.shadow;if(E.map&&(n.spotLightMap[S]=E.map,S++,z.updateMatrices(E),E.castShadow&&w++),n.spotLightMatrix[x]=z.matrix,E.castShadow){let N=e.get(E);N.shadowIntensity=z.intensity,N.shadowBias=z.bias,N.shadowNormalBias=z.normalBias,N.shadowRadius=z.radius,N.shadowMapSize=z.mapSize,n.spotShadow[x]=N,n.spotShadowMap[x]=O,v++}x++}else if(E.isRectAreaLight){let L=t.get(E);L.color.copy(R).multiplyScalar(U),L.halfWidth.set(E.width*.5,0,0),L.halfHeight.set(0,E.height*.5,0),n.rectArea[m]=L,m++}else if(E.isPointLight){let L=t.get(E);if(L.color.copy(E.color).multiplyScalar(E.intensity),L.distance=E.distance,L.decay=E.decay,E.castShadow){let z=E.shadow,N=e.get(E);N.shadowIntensity=z.intensity,N.shadowBias=z.bias,N.shadowNormalBias=z.normalBias,N.shadowRadius=z.radius,N.shadowMapSize=z.mapSize,N.shadowCameraNear=z.camera.near,N.shadowCameraFar=z.camera.far,n.pointShadow[g]=N,n.pointShadowMap[g]=O,n.pointShadowMatrix[g]=E.shadow.matrix,b++}n.point[g]=L,g++}else if(E.isHemisphereLight){let L=t.get(E);L.skyColor.copy(E.color).multiplyScalar(U),L.groundColor.copy(E.groundColor).multiplyScalar(U),n.hemi[f]=L,f++}}m>0&&(i.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=pt.LTC_FLOAT_1,n.rectAreaLTC2=pt.LTC_FLOAT_2):(n.rectAreaLTC1=pt.LTC_HALF_1,n.rectAreaLTC2=pt.LTC_HALF_2)),n.ambient[0]=u,n.ambient[1]=h,n.ambient[2]=d;let I=n.hash;(I.directionalLength!==p||I.pointLength!==g||I.spotLength!==x||I.rectAreaLength!==m||I.hemiLength!==f||I.numDirectionalShadows!==y||I.numPointShadows!==b||I.numSpotShadows!==v||I.numSpotMaps!==S||I.numLightProbes!==C)&&(n.directional.length=p,n.spot.length=x,n.rectArea.length=m,n.point.length=g,n.hemi.length=f,n.directionalShadow.length=y,n.directionalShadowMap.length=y,n.pointShadow.length=b,n.pointShadowMap.length=b,n.spotShadow.length=v,n.spotShadowMap.length=v,n.directionalShadowMatrix.length=y,n.pointShadowMatrix.length=b,n.spotLightMatrix.length=v+S-w,n.spotLightMap.length=S,n.numSpotLightShadowsWithMaps=w,n.numLightProbes=C,I.directionalLength=p,I.pointLength=g,I.spotLength=x,I.rectAreaLength=m,I.hemiLength=f,I.numDirectionalShadows=y,I.numPointShadows=b,I.numSpotShadows=v,I.numSpotMaps=S,I.numLightProbes=C,n.version=ag++)}function c(l,u){let h=0,d=0,p=0,g=0,x=0,m=u.matrixWorldInverse;for(let f=0,y=l.length;f<y;f++){let b=l[f];if(b.isDirectionalLight){let v=n.directional[h];v.direction.setFromMatrixPosition(b.matrixWorld),s.setFromMatrixPosition(b.target.matrixWorld),v.direction.sub(s),v.direction.transformDirection(m),h++}else if(b.isSpotLight){let v=n.spot[p];v.position.setFromMatrixPosition(b.matrixWorld),v.position.applyMatrix4(m),v.direction.setFromMatrixPosition(b.matrixWorld),s.setFromMatrixPosition(b.target.matrixWorld),v.direction.sub(s),v.direction.transformDirection(m),p++}else if(b.isRectAreaLight){let v=n.rectArea[g];v.position.setFromMatrixPosition(b.matrixWorld),v.position.applyMatrix4(m),o.identity(),r.copy(b.matrixWorld),r.premultiply(m),o.extractRotation(r),v.halfWidth.set(b.width*.5,0,0),v.halfHeight.set(0,b.height*.5,0),v.halfWidth.applyMatrix4(o),v.halfHeight.applyMatrix4(o),g++}else if(b.isPointLight){let v=n.point[d];v.position.setFromMatrixPosition(b.matrixWorld),v.position.applyMatrix4(m),d++}else if(b.isHemisphereLight){let v=n.hemi[x];v.direction.setFromMatrixPosition(b.matrixWorld),v.direction.transformDirection(m),x++}}}return{setup:a,setupView:c,state:n}}function eu(i){let t=new lg(i),e=[],n=[];function s(u){l.camera=u,e.length=0,n.length=0}function r(u){e.push(u)}function o(u){n.push(u)}function a(){t.setup(e)}function c(u){t.setupView(e,u)}let l={lightsArray:e,shadowsArray:n,camera:null,lights:t,transmissionRenderTarget:{}};return{init:s,state:l,setupLights:a,setupLightsView:c,pushLight:r,pushShadow:o}}function hg(i){let t=new WeakMap;function e(s,r=0){let o=t.get(s),a;return o===void 0?(a=new eu(i),t.set(s,[a])):r>=o.length?(a=new eu(i),o.push(a)):a=o[r],a}function n(){t=new WeakMap}return{get:e,dispose:n}}var ug=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,dg=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function fg(i,t,e){let n=new Ci,s=new $t,r=new $t,o=new ue,a=new io({depthPacking:vh}),c=new so,l={},u=e.maxTextureSize,h={[Vn]:Ke,[Ke]:Vn,[de]:de},d=new Jt({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new $t},radius:{value:4}},vertexShader:ug,fragmentShader:dg}),p=d.clone();p.defines.HORIZONTAL_PASS=1;let g=new He;g.setAttribute("position",new tn(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));let x=new Te(g,d),m=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=lc;let f=this.type;this.render=function(w,C,I){if(m.enabled===!1||m.autoUpdate===!1&&m.needsUpdate===!1||w.length===0)return;let M=i.getRenderTarget(),_=i.getActiveCubeFace(),E=i.getActiveMipmapLevel(),R=i.state;R.setBlending(Wn),R.buffers.depth.getReversed()===!0?R.buffers.color.setClear(0,0,0,0):R.buffers.color.setClear(1,1,1,1),R.buffers.depth.setTest(!0),R.setScissorTest(!1);let U=f!==Rn&&this.type===Rn,F=f===Rn&&this.type!==Rn;for(let O=0,L=w.length;O<L;O++){let z=w[O],N=z.shadow;if(N===void 0){console.warn("THREE.WebGLShadowMap:",z,"has no shadow.");continue}if(N.autoUpdate===!1&&N.needsUpdate===!1)continue;s.copy(N.mapSize);let Y=N.getFrameExtents();if(s.multiply(Y),r.copy(N.mapSize),(s.x>u||s.y>u)&&(s.x>u&&(r.x=Math.floor(u/Y.x),s.x=r.x*Y.x,N.mapSize.x=r.x),s.y>u&&(r.y=Math.floor(u/Y.y),s.y=r.y*Y.y,N.mapSize.y=r.y)),N.map===null||U===!0||F===!0){let Z=this.type!==Rn?{minFilter:Ve,magFilter:Ve}:{};N.map!==null&&N.map.dispose(),N.map=new En(s.x,s.y,Z),N.map.texture.name=z.name+".shadowMap",N.camera.updateProjectionMatrix()}i.setRenderTarget(N.map),i.clear();let j=N.getViewportCount();for(let Z=0;Z<j;Z++){let lt=N.getViewport(Z);o.set(r.x*lt.x,r.y*lt.y,r.x*lt.z,r.y*lt.w),R.viewport(o),N.updateMatrices(z,Z),n=N.getFrustum(),v(C,I,N.camera,z,this.type)}N.isPointLightShadow!==!0&&this.type===Rn&&y(N,I),N.needsUpdate=!1}f=this.type,m.needsUpdate=!1,i.setRenderTarget(M,_,E)};function y(w,C){let I=t.update(x);d.defines.VSM_SAMPLES!==w.blurSamples&&(d.defines.VSM_SAMPLES=w.blurSamples,p.defines.VSM_SAMPLES=w.blurSamples,d.needsUpdate=!0,p.needsUpdate=!0),w.mapPass===null&&(w.mapPass=new En(s.x,s.y)),d.uniforms.shadow_pass.value=w.map.texture,d.uniforms.resolution.value=w.mapSize,d.uniforms.radius.value=w.radius,i.setRenderTarget(w.mapPass),i.clear(),i.renderBufferDirect(C,null,I,d,x,null),p.uniforms.shadow_pass.value=w.mapPass.texture,p.uniforms.resolution.value=w.mapSize,p.uniforms.radius.value=w.radius,i.setRenderTarget(w.map),i.clear(),i.renderBufferDirect(C,null,I,p,x,null)}function b(w,C,I,M){let _=null,E=I.isPointLight===!0?w.customDistanceMaterial:w.customDepthMaterial;if(E!==void 0)_=E;else if(_=I.isPointLight===!0?c:a,i.localClippingEnabled&&C.clipShadows===!0&&Array.isArray(C.clippingPlanes)&&C.clippingPlanes.length!==0||C.displacementMap&&C.displacementScale!==0||C.alphaMap&&C.alphaTest>0||C.map&&C.alphaTest>0||C.alphaToCoverage===!0){let R=_.uuid,U=C.uuid,F=l[R];F===void 0&&(F={},l[R]=F);let O=F[U];O===void 0&&(O=_.clone(),F[U]=O,C.addEventListener("dispose",S)),_=O}if(_.visible=C.visible,_.wireframe=C.wireframe,M===Rn?_.side=C.shadowSide!==null?C.shadowSide:C.side:_.side=C.shadowSide!==null?C.shadowSide:h[C.side],_.alphaMap=C.alphaMap,_.alphaTest=C.alphaToCoverage===!0?.5:C.alphaTest,_.map=C.map,_.clipShadows=C.clipShadows,_.clippingPlanes=C.clippingPlanes,_.clipIntersection=C.clipIntersection,_.displacementMap=C.displacementMap,_.displacementScale=C.displacementScale,_.displacementBias=C.displacementBias,_.wireframeLinewidth=C.wireframeLinewidth,_.linewidth=C.linewidth,I.isPointLight===!0&&_.isMeshDistanceMaterial===!0){let R=i.properties.get(_);R.light=I}return _}function v(w,C,I,M,_){if(w.visible===!1)return;if(w.layers.test(C.layers)&&(w.isMesh||w.isLine||w.isPoints)&&(w.castShadow||w.receiveShadow&&_===Rn)&&(!w.frustumCulled||n.intersectsObject(w))){w.modelViewMatrix.multiplyMatrices(I.matrixWorldInverse,w.matrixWorld);let U=t.update(w),F=w.material;if(Array.isArray(F)){let O=U.groups;for(let L=0,z=O.length;L<z;L++){let N=O[L],Y=F[N.materialIndex];if(Y&&Y.visible){let j=b(w,Y,M,_);w.onBeforeShadow(i,w,C,I,U,j,N),i.renderBufferDirect(I,null,U,j,w,N),w.onAfterShadow(i,w,C,I,U,j,N)}}}else if(F.visible){let O=b(w,F,M,_);w.onBeforeShadow(i,w,C,I,U,O,null),i.renderBufferDirect(I,null,U,O,w,null),w.onAfterShadow(i,w,C,I,U,O,null)}}let R=w.children;for(let U=0,F=R.length;U<F;U++)v(R[U],C,I,M,_)}function S(w){w.target.removeEventListener("dispose",S);for(let I in l){let M=l[I],_=w.target.uuid;_ in M&&(M[_].dispose(),delete M[_])}}}var pg={[xo]:vo,[_o]:bo,[yo]:So,[Ti]:Mo,[vo]:xo,[bo]:_o,[So]:yo,[Mo]:Ti};function mg(i,t){function e(){let B=!1,ot=new ue,ut=null,bt=new ue(0,0,0,0);return{setMask:function(it){ut!==it&&!B&&(i.colorMask(it,it,it,it),ut=it)},setLocked:function(it){B=it},setClear:function(it,tt,Et,Ht,xe){xe===!0&&(it*=Ht,tt*=Ht,Et*=Ht),ot.set(it,tt,Et,Ht),bt.equals(ot)===!1&&(i.clearColor(it,tt,Et,Ht),bt.copy(ot))},reset:function(){B=!1,ut=null,bt.set(-1,0,0,0)}}}function n(){let B=!1,ot=!1,ut=null,bt=null,it=null;return{setReversed:function(tt){if(ot!==tt){let Et=t.get("EXT_clip_control");tt?Et.clipControlEXT(Et.LOWER_LEFT_EXT,Et.ZERO_TO_ONE_EXT):Et.clipControlEXT(Et.LOWER_LEFT_EXT,Et.NEGATIVE_ONE_TO_ONE_EXT),ot=tt;let Ht=it;it=null,this.setClear(Ht)}},getReversed:function(){return ot},setTest:function(tt){tt?$(i.DEPTH_TEST):at(i.DEPTH_TEST)},setMask:function(tt){ut!==tt&&!B&&(i.depthMask(tt),ut=tt)},setFunc:function(tt){if(ot&&(tt=pg[tt]),bt!==tt){switch(tt){case xo:i.depthFunc(i.NEVER);break;case vo:i.depthFunc(i.ALWAYS);break;case _o:i.depthFunc(i.LESS);break;case Ti:i.depthFunc(i.LEQUAL);break;case yo:i.depthFunc(i.EQUAL);break;case Mo:i.depthFunc(i.GEQUAL);break;case bo:i.depthFunc(i.GREATER);break;case So:i.depthFunc(i.NOTEQUAL);break;default:i.depthFunc(i.LEQUAL)}bt=tt}},setLocked:function(tt){B=tt},setClear:function(tt){it!==tt&&(ot&&(tt=1-tt),i.clearDepth(tt),it=tt)},reset:function(){B=!1,ut=null,bt=null,it=null,ot=!1}}}function s(){let B=!1,ot=null,ut=null,bt=null,it=null,tt=null,Et=null,Ht=null,xe=null;return{setTest:function(re){B||(re?$(i.STENCIL_TEST):at(i.STENCIL_TEST))},setMask:function(re){ot!==re&&!B&&(i.stencilMask(re),ot=re)},setFunc:function(re,Dn,Sn){(ut!==re||bt!==Dn||it!==Sn)&&(i.stencilFunc(re,Dn,Sn),ut=re,bt=Dn,it=Sn)},setOp:function(re,Dn,Sn){(tt!==re||Et!==Dn||Ht!==Sn)&&(i.stencilOp(re,Dn,Sn),tt=re,Et=Dn,Ht=Sn)},setLocked:function(re){B=re},setClear:function(re){xe!==re&&(i.clearStencil(re),xe=re)},reset:function(){B=!1,ot=null,ut=null,bt=null,it=null,tt=null,Et=null,Ht=null,xe=null}}}let r=new e,o=new n,a=new s,c=new WeakMap,l=new WeakMap,u={},h={},d=new WeakMap,p=[],g=null,x=!1,m=null,f=null,y=null,b=null,v=null,S=null,w=null,C=new Yt(0,0,0),I=0,M=!1,_=null,E=null,R=null,U=null,F=null,O=i.getParameter(i.MAX_COMBINED_TEXTURE_IMAGE_UNITS),L=!1,z=0,N=i.getParameter(i.VERSION);N.indexOf("WebGL")!==-1?(z=parseFloat(/^WebGL (\d)/.exec(N)[1]),L=z>=1):N.indexOf("OpenGL ES")!==-1&&(z=parseFloat(/^OpenGL ES (\d)/.exec(N)[1]),L=z>=2);let Y=null,j={},Z=i.getParameter(i.SCISSOR_BOX),lt=i.getParameter(i.VIEWPORT),At=new ue().fromArray(Z),Ot=new ue().fromArray(lt);function St(B,ot,ut,bt){let it=new Uint8Array(4),tt=i.createTexture();i.bindTexture(B,tt),i.texParameteri(B,i.TEXTURE_MIN_FILTER,i.NEAREST),i.texParameteri(B,i.TEXTURE_MAG_FILTER,i.NEAREST);for(let Et=0;Et<ut;Et++)B===i.TEXTURE_3D||B===i.TEXTURE_2D_ARRAY?i.texImage3D(ot,0,i.RGBA,1,1,bt,0,i.RGBA,i.UNSIGNED_BYTE,it):i.texImage2D(ot+Et,0,i.RGBA,1,1,0,i.RGBA,i.UNSIGNED_BYTE,it);return tt}let q={};q[i.TEXTURE_2D]=St(i.TEXTURE_2D,i.TEXTURE_2D,1),q[i.TEXTURE_CUBE_MAP]=St(i.TEXTURE_CUBE_MAP,i.TEXTURE_CUBE_MAP_POSITIVE_X,6),q[i.TEXTURE_2D_ARRAY]=St(i.TEXTURE_2D_ARRAY,i.TEXTURE_2D_ARRAY,1,1),q[i.TEXTURE_3D]=St(i.TEXTURE_3D,i.TEXTURE_3D,1,1),r.setClear(0,0,0,1),o.setClear(1),a.setClear(0),$(i.DEPTH_TEST),o.setFunc(Ti),Ft(!1),gt(cc),$(i.CULL_FACE),Wt(Wn);function $(B){u[B]!==!0&&(i.enable(B),u[B]=!0)}function at(B){u[B]!==!1&&(i.disable(B),u[B]=!1)}function ht(B,ot){return h[B]!==ot?(i.bindFramebuffer(B,ot),h[B]=ot,B===i.DRAW_FRAMEBUFFER&&(h[i.FRAMEBUFFER]=ot),B===i.FRAMEBUFFER&&(h[i.DRAW_FRAMEBUFFER]=ot),!0):!1}function dt(B,ot){let ut=p,bt=!1;if(B){ut=d.get(ot),ut===void 0&&(ut=[],d.set(ot,ut));let it=B.textures;if(ut.length!==it.length||ut[0]!==i.COLOR_ATTACHMENT0){for(let tt=0,Et=it.length;tt<Et;tt++)ut[tt]=i.COLOR_ATTACHMENT0+tt;ut.length=it.length,bt=!0}}else ut[0]!==i.BACK&&(ut[0]=i.BACK,bt=!0);bt&&i.drawBuffers(ut)}function Pt(B){return g!==B?(i.useProgram(B),g=B,!0):!1}let te={[si]:i.FUNC_ADD,[Wl]:i.FUNC_SUBTRACT,[Xl]:i.FUNC_REVERSE_SUBTRACT};te[ql]=i.MIN,te[Yl]=i.MAX;let D={[Zl]:i.ZERO,[$l]:i.ONE,[Jl]:i.SRC_COLOR,[Gr]:i.SRC_ALPHA,[nh]:i.SRC_ALPHA_SATURATE,[th]:i.DST_COLOR,[jl]:i.DST_ALPHA,[Kl]:i.ONE_MINUS_SRC_COLOR,[Wr]:i.ONE_MINUS_SRC_ALPHA,[eh]:i.ONE_MINUS_DST_COLOR,[Ql]:i.ONE_MINUS_DST_ALPHA,[ih]:i.CONSTANT_COLOR,[sh]:i.ONE_MINUS_CONSTANT_COLOR,[rh]:i.CONSTANT_ALPHA,[oh]:i.ONE_MINUS_CONSTANT_ALPHA};function Wt(B,ot,ut,bt,it,tt,Et,Ht,xe,re){if(B===Wn){x===!0&&(at(i.BLEND),x=!1);return}if(x===!1&&($(i.BLEND),x=!0),B!==Gl){if(B!==m||re!==M){if((f!==si||v!==si)&&(i.blendEquation(i.FUNC_ADD),f=si,v=si),re)switch(B){case wi:i.blendFuncSeparate(i.ONE,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case ci:i.blendFunc(i.ONE,i.ONE);break;case hc:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case uc:i.blendFuncSeparate(i.DST_COLOR,i.ONE_MINUS_SRC_ALPHA,i.ZERO,i.ONE);break;default:console.error("THREE.WebGLState: Invalid blending: ",B);break}else switch(B){case wi:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case ci:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE,i.ONE,i.ONE);break;case hc:console.error("THREE.WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case uc:console.error("THREE.WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:console.error("THREE.WebGLState: Invalid blending: ",B);break}y=null,b=null,S=null,w=null,C.set(0,0,0),I=0,m=B,M=re}return}it=it||ot,tt=tt||ut,Et=Et||bt,(ot!==f||it!==v)&&(i.blendEquationSeparate(te[ot],te[it]),f=ot,v=it),(ut!==y||bt!==b||tt!==S||Et!==w)&&(i.blendFuncSeparate(D[ut],D[bt],D[tt],D[Et]),y=ut,b=bt,S=tt,w=Et),(Ht.equals(C)===!1||xe!==I)&&(i.blendColor(Ht.r,Ht.g,Ht.b,xe),C.copy(Ht),I=xe),m=B,M=!1}function Ut(B,ot){B.side===de?at(i.CULL_FACE):$(i.CULL_FACE);let ut=B.side===Ke;ot&&(ut=!ut),Ft(ut),B.blending===wi&&B.transparent===!1?Wt(Wn):Wt(B.blending,B.blendEquation,B.blendSrc,B.blendDst,B.blendEquationAlpha,B.blendSrcAlpha,B.blendDstAlpha,B.blendColor,B.blendAlpha,B.premultipliedAlpha),o.setFunc(B.depthFunc),o.setTest(B.depthTest),o.setMask(B.depthWrite),r.setMask(B.colorWrite);let bt=B.stencilWrite;a.setTest(bt),bt&&(a.setMask(B.stencilWriteMask),a.setFunc(B.stencilFunc,B.stencilRef,B.stencilFuncMask),a.setOp(B.stencilFail,B.stencilZFail,B.stencilZPass)),yt(B.polygonOffset,B.polygonOffsetFactor,B.polygonOffsetUnits),B.alphaToCoverage===!0?$(i.SAMPLE_ALPHA_TO_COVERAGE):at(i.SAMPLE_ALPHA_TO_COVERAGE)}function Ft(B){_!==B&&(B?i.frontFace(i.CW):i.frontFace(i.CCW),_=B)}function gt(B){B!==kl?($(i.CULL_FACE),B!==E&&(B===cc?i.cullFace(i.BACK):B===Vl?i.cullFace(i.FRONT):i.cullFace(i.FRONT_AND_BACK))):at(i.CULL_FACE),E=B}function ne(B){B!==R&&(L&&i.lineWidth(B),R=B)}function yt(B,ot,ut){B?($(i.POLYGON_OFFSET_FILL),(U!==ot||F!==ut)&&(i.polygonOffset(ot,ut),U=ot,F=ut)):at(i.POLYGON_OFFSET_FILL)}function Vt(B){B?$(i.SCISSOR_TEST):at(i.SCISSOR_TEST)}function ve(B){B===void 0&&(B=i.TEXTURE0+O-1),Y!==B&&(i.activeTexture(B),Y=B)}function oe(B,ot,ut){ut===void 0&&(Y===null?ut=i.TEXTURE0+O-1:ut=Y);let bt=j[ut];bt===void 0&&(bt={type:void 0,texture:void 0},j[ut]=bt),(bt.type!==B||bt.texture!==ot)&&(Y!==ut&&(i.activeTexture(ut),Y=ut),i.bindTexture(B,ot||q[B]),bt.type=B,bt.texture=ot)}function P(){let B=j[Y];B!==void 0&&B.type!==void 0&&(i.bindTexture(B.type,null),B.type=void 0,B.texture=void 0)}function T(){try{i.compressedTexImage2D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function G(){try{i.compressedTexImage3D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function K(){try{i.texSubImage2D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function et(){try{i.texSubImage3D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function J(){try{i.compressedTexSubImage2D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function Lt(){try{i.compressedTexSubImage3D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function ct(){try{i.texStorage2D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function Ct(){try{i.texStorage3D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function Rt(){try{i.texImage2D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function rt(){try{i.texImage3D(...arguments)}catch(B){console.error("THREE.WebGLState:",B)}}function vt(B){At.equals(B)===!1&&(i.scissor(B.x,B.y,B.z,B.w),At.copy(B))}function zt(B){Ot.equals(B)===!1&&(i.viewport(B.x,B.y,B.z,B.w),Ot.copy(B))}function It(B,ot){let ut=l.get(ot);ut===void 0&&(ut=new WeakMap,l.set(ot,ut));let bt=ut.get(B);bt===void 0&&(bt=i.getUniformBlockIndex(ot,B.name),ut.set(B,bt))}function mt(B,ot){let bt=l.get(ot).get(B);c.get(ot)!==bt&&(i.uniformBlockBinding(ot,bt,B.__bindingPointIndex),c.set(ot,bt))}function Xt(){i.disable(i.BLEND),i.disable(i.CULL_FACE),i.disable(i.DEPTH_TEST),i.disable(i.POLYGON_OFFSET_FILL),i.disable(i.SCISSOR_TEST),i.disable(i.STENCIL_TEST),i.disable(i.SAMPLE_ALPHA_TO_COVERAGE),i.blendEquation(i.FUNC_ADD),i.blendFunc(i.ONE,i.ZERO),i.blendFuncSeparate(i.ONE,i.ZERO,i.ONE,i.ZERO),i.blendColor(0,0,0,0),i.colorMask(!0,!0,!0,!0),i.clearColor(0,0,0,0),i.depthMask(!0),i.depthFunc(i.LESS),o.setReversed(!1),i.clearDepth(1),i.stencilMask(4294967295),i.stencilFunc(i.ALWAYS,0,4294967295),i.stencilOp(i.KEEP,i.KEEP,i.KEEP),i.clearStencil(0),i.cullFace(i.BACK),i.frontFace(i.CCW),i.polygonOffset(0,0),i.activeTexture(i.TEXTURE0),i.bindFramebuffer(i.FRAMEBUFFER,null),i.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),i.bindFramebuffer(i.READ_FRAMEBUFFER,null),i.useProgram(null),i.lineWidth(1),i.scissor(0,0,i.canvas.width,i.canvas.height),i.viewport(0,0,i.canvas.width,i.canvas.height),u={},Y=null,j={},h={},d=new WeakMap,p=[],g=null,x=!1,m=null,f=null,y=null,b=null,v=null,S=null,w=null,C=new Yt(0,0,0),I=0,M=!1,_=null,E=null,R=null,U=null,F=null,At.set(0,0,i.canvas.width,i.canvas.height),Ot.set(0,0,i.canvas.width,i.canvas.height),r.reset(),o.reset(),a.reset()}return{buffers:{color:r,depth:o,stencil:a},enable:$,disable:at,bindFramebuffer:ht,drawBuffers:dt,useProgram:Pt,setBlending:Wt,setMaterial:Ut,setFlipSided:Ft,setCullFace:gt,setLineWidth:ne,setPolygonOffset:yt,setScissorTest:Vt,activeTexture:ve,bindTexture:oe,unbindTexture:P,compressedTexImage2D:T,compressedTexImage3D:G,texImage2D:Rt,texImage3D:rt,updateUBOMapping:It,uniformBlockBinding:mt,texStorage2D:ct,texStorage3D:Ct,texSubImage2D:K,texSubImage3D:et,compressedTexSubImage2D:J,compressedTexSubImage3D:Lt,scissor:vt,viewport:zt,reset:Xt}}function gg(i,t,e,n,s,r,o){let a=t.has("WEBGL_multisampled_render_to_texture")?t.get("WEBGL_multisampled_render_to_texture"):null,c=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),l=new $t,u=new WeakMap,h,d=new WeakMap,p=!1;try{p=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function g(P,T){return p?new OffscreenCanvas(P,T):Fs("canvas")}function x(P,T,G){let K=1,et=oe(P);if((et.width>G||et.height>G)&&(K=G/Math.max(et.width,et.height)),K<1)if(typeof HTMLImageElement<"u"&&P instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&P instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&P instanceof ImageBitmap||typeof VideoFrame<"u"&&P instanceof VideoFrame){let J=Math.floor(K*et.width),Lt=Math.floor(K*et.height);h===void 0&&(h=g(J,Lt));let ct=T?g(J,Lt):h;return ct.width=J,ct.height=Lt,ct.getContext("2d").drawImage(P,0,0,J,Lt),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+et.width+"x"+et.height+") to ("+J+"x"+Lt+")."),ct}else return"data"in P&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+et.width+"x"+et.height+")."),P;return P}function m(P){return P.generateMipmaps}function f(P){i.generateMipmap(P)}function y(P){return P.isWebGLCubeRenderTarget?i.TEXTURE_CUBE_MAP:P.isWebGL3DRenderTarget?i.TEXTURE_3D:P.isWebGLArrayRenderTarget||P.isCompressedArrayTexture?i.TEXTURE_2D_ARRAY:i.TEXTURE_2D}function b(P,T,G,K,et=!1){if(P!==null){if(i[P]!==void 0)return i[P];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+P+"'")}let J=T;if(T===i.RED&&(G===i.FLOAT&&(J=i.R32F),G===i.HALF_FLOAT&&(J=i.R16F),G===i.UNSIGNED_BYTE&&(J=i.R8)),T===i.RED_INTEGER&&(G===i.UNSIGNED_BYTE&&(J=i.R8UI),G===i.UNSIGNED_SHORT&&(J=i.R16UI),G===i.UNSIGNED_INT&&(J=i.R32UI),G===i.BYTE&&(J=i.R8I),G===i.SHORT&&(J=i.R16I),G===i.INT&&(J=i.R32I)),T===i.RG&&(G===i.FLOAT&&(J=i.RG32F),G===i.HALF_FLOAT&&(J=i.RG16F),G===i.UNSIGNED_BYTE&&(J=i.RG8)),T===i.RG_INTEGER&&(G===i.UNSIGNED_BYTE&&(J=i.RG8UI),G===i.UNSIGNED_SHORT&&(J=i.RG16UI),G===i.UNSIGNED_INT&&(J=i.RG32UI),G===i.BYTE&&(J=i.RG8I),G===i.SHORT&&(J=i.RG16I),G===i.INT&&(J=i.RG32I)),T===i.RGB_INTEGER&&(G===i.UNSIGNED_BYTE&&(J=i.RGB8UI),G===i.UNSIGNED_SHORT&&(J=i.RGB16UI),G===i.UNSIGNED_INT&&(J=i.RGB32UI),G===i.BYTE&&(J=i.RGB8I),G===i.SHORT&&(J=i.RGB16I),G===i.INT&&(J=i.RGB32I)),T===i.RGBA_INTEGER&&(G===i.UNSIGNED_BYTE&&(J=i.RGBA8UI),G===i.UNSIGNED_SHORT&&(J=i.RGBA16UI),G===i.UNSIGNED_INT&&(J=i.RGBA32UI),G===i.BYTE&&(J=i.RGBA8I),G===i.SHORT&&(J=i.RGBA16I),G===i.INT&&(J=i.RGBA32I)),T===i.RGB&&(G===i.UNSIGNED_INT_5_9_9_9_REV&&(J=i.RGB9_E5),G===i.UNSIGNED_INT_10F_11F_11F_REV&&(J=i.R11F_G11F_B10F)),T===i.RGBA){let Lt=et?Ds:Qt.getTransfer(K);G===i.FLOAT&&(J=i.RGBA32F),G===i.HALF_FLOAT&&(J=i.RGBA16F),G===i.UNSIGNED_BYTE&&(J=Lt===ae?i.SRGB8_ALPHA8:i.RGBA8),G===i.UNSIGNED_SHORT_4_4_4_4&&(J=i.RGBA4),G===i.UNSIGNED_SHORT_5_5_5_1&&(J=i.RGB5_A1)}return(J===i.R16F||J===i.R32F||J===i.RG16F||J===i.RG32F||J===i.RGBA16F||J===i.RGBA32F)&&t.get("EXT_color_buffer_float"),J}function v(P,T){let G;return P?T===null||T===hi||T===fs?G=i.DEPTH24_STENCIL8:T===bn?G=i.DEPTH32F_STENCIL8:T===us&&(G=i.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):T===null||T===hi||T===fs?G=i.DEPTH_COMPONENT24:T===bn?G=i.DEPTH_COMPONENT32F:T===us&&(G=i.DEPTH_COMPONENT16),G}function S(P,T){return m(P)===!0||P.isFramebufferTexture&&P.minFilter!==Ve&&P.minFilter!==Ze?Math.log2(Math.max(T.width,T.height))+1:P.mipmaps!==void 0&&P.mipmaps.length>0?P.mipmaps.length:P.isCompressedTexture&&Array.isArray(P.image)?T.mipmaps.length:1}function w(P){let T=P.target;T.removeEventListener("dispose",w),I(T),T.isVideoTexture&&u.delete(T)}function C(P){let T=P.target;T.removeEventListener("dispose",C),_(T)}function I(P){let T=n.get(P);if(T.__webglInit===void 0)return;let G=P.source,K=d.get(G);if(K){let et=K[T.__cacheKey];et.usedTimes--,et.usedTimes===0&&M(P),Object.keys(K).length===0&&d.delete(G)}n.remove(P)}function M(P){let T=n.get(P);i.deleteTexture(T.__webglTexture);let G=P.source,K=d.get(G);delete K[T.__cacheKey],o.memory.textures--}function _(P){let T=n.get(P);if(P.depthTexture&&(P.depthTexture.dispose(),n.remove(P.depthTexture)),P.isWebGLCubeRenderTarget)for(let K=0;K<6;K++){if(Array.isArray(T.__webglFramebuffer[K]))for(let et=0;et<T.__webglFramebuffer[K].length;et++)i.deleteFramebuffer(T.__webglFramebuffer[K][et]);else i.deleteFramebuffer(T.__webglFramebuffer[K]);T.__webglDepthbuffer&&i.deleteRenderbuffer(T.__webglDepthbuffer[K])}else{if(Array.isArray(T.__webglFramebuffer))for(let K=0;K<T.__webglFramebuffer.length;K++)i.deleteFramebuffer(T.__webglFramebuffer[K]);else i.deleteFramebuffer(T.__webglFramebuffer);if(T.__webglDepthbuffer&&i.deleteRenderbuffer(T.__webglDepthbuffer),T.__webglMultisampledFramebuffer&&i.deleteFramebuffer(T.__webglMultisampledFramebuffer),T.__webglColorRenderbuffer)for(let K=0;K<T.__webglColorRenderbuffer.length;K++)T.__webglColorRenderbuffer[K]&&i.deleteRenderbuffer(T.__webglColorRenderbuffer[K]);T.__webglDepthRenderbuffer&&i.deleteRenderbuffer(T.__webglDepthRenderbuffer)}let G=P.textures;for(let K=0,et=G.length;K<et;K++){let J=n.get(G[K]);J.__webglTexture&&(i.deleteTexture(J.__webglTexture),o.memory.textures--),n.remove(G[K])}n.remove(P)}let E=0;function R(){E=0}function U(){let P=E;return P>=s.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+P+" texture units while this GPU supports only "+s.maxTextures),E+=1,P}function F(P){let T=[];return T.push(P.wrapS),T.push(P.wrapT),T.push(P.wrapR||0),T.push(P.magFilter),T.push(P.minFilter),T.push(P.anisotropy),T.push(P.internalFormat),T.push(P.format),T.push(P.type),T.push(P.generateMipmaps),T.push(P.premultiplyAlpha),T.push(P.flipY),T.push(P.unpackAlignment),T.push(P.colorSpace),T.join()}function O(P,T){let G=n.get(P);if(P.isVideoTexture&&Vt(P),P.isRenderTargetTexture===!1&&P.isExternalTexture!==!0&&P.version>0&&G.__version!==P.version){let K=P.image;if(K===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(K.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{q(G,P,T);return}}else P.isExternalTexture&&(G.__webglTexture=P.sourceTexture?P.sourceTexture:null);e.bindTexture(i.TEXTURE_2D,G.__webglTexture,i.TEXTURE0+T)}function L(P,T){let G=n.get(P);if(P.isRenderTargetTexture===!1&&P.version>0&&G.__version!==P.version){q(G,P,T);return}e.bindTexture(i.TEXTURE_2D_ARRAY,G.__webglTexture,i.TEXTURE0+T)}function z(P,T){let G=n.get(P);if(P.isRenderTargetTexture===!1&&P.version>0&&G.__version!==P.version){q(G,P,T);return}e.bindTexture(i.TEXTURE_3D,G.__webglTexture,i.TEXTURE0+T)}function N(P,T){let G=n.get(P);if(P.version>0&&G.__version!==P.version){$(G,P,T);return}e.bindTexture(i.TEXTURE_CUBE_MAP,G.__webglTexture,i.TEXTURE0+T)}let Y={[Xr]:i.REPEAT,[ii]:i.CLAMP_TO_EDGE,[qr]:i.MIRRORED_REPEAT},j={[Ve]:i.NEAREST,[gh]:i.NEAREST_MIPMAP_NEAREST,[js]:i.NEAREST_MIPMAP_LINEAR,[Ze]:i.LINEAR,[Eo]:i.LINEAR_MIPMAP_NEAREST,[li]:i.LINEAR_MIPMAP_LINEAR},Z={[Mh]:i.NEVER,[Ah]:i.ALWAYS,[bh]:i.LESS,[Mc]:i.LEQUAL,[Sh]:i.EQUAL,[Eh]:i.GEQUAL,[wh]:i.GREATER,[Th]:i.NOTEQUAL};function lt(P,T){if(T.type===bn&&t.has("OES_texture_float_linear")===!1&&(T.magFilter===Ze||T.magFilter===Eo||T.magFilter===js||T.magFilter===li||T.minFilter===Ze||T.minFilter===Eo||T.minFilter===js||T.minFilter===li)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),i.texParameteri(P,i.TEXTURE_WRAP_S,Y[T.wrapS]),i.texParameteri(P,i.TEXTURE_WRAP_T,Y[T.wrapT]),(P===i.TEXTURE_3D||P===i.TEXTURE_2D_ARRAY)&&i.texParameteri(P,i.TEXTURE_WRAP_R,Y[T.wrapR]),i.texParameteri(P,i.TEXTURE_MAG_FILTER,j[T.magFilter]),i.texParameteri(P,i.TEXTURE_MIN_FILTER,j[T.minFilter]),T.compareFunction&&(i.texParameteri(P,i.TEXTURE_COMPARE_MODE,i.COMPARE_REF_TO_TEXTURE),i.texParameteri(P,i.TEXTURE_COMPARE_FUNC,Z[T.compareFunction])),t.has("EXT_texture_filter_anisotropic")===!0){if(T.magFilter===Ve||T.minFilter!==js&&T.minFilter!==li||T.type===bn&&t.has("OES_texture_float_linear")===!1)return;if(T.anisotropy>1||n.get(T).__currentAnisotropy){let G=t.get("EXT_texture_filter_anisotropic");i.texParameterf(P,G.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(T.anisotropy,s.getMaxAnisotropy())),n.get(T).__currentAnisotropy=T.anisotropy}}}function At(P,T){let G=!1;P.__webglInit===void 0&&(P.__webglInit=!0,T.addEventListener("dispose",w));let K=T.source,et=d.get(K);et===void 0&&(et={},d.set(K,et));let J=F(T);if(J!==P.__cacheKey){et[J]===void 0&&(et[J]={texture:i.createTexture(),usedTimes:0},o.memory.textures++,G=!0),et[J].usedTimes++;let Lt=et[P.__cacheKey];Lt!==void 0&&(et[P.__cacheKey].usedTimes--,Lt.usedTimes===0&&M(T)),P.__cacheKey=J,P.__webglTexture=et[J].texture}return G}function Ot(P,T,G){return Math.floor(Math.floor(P/G)/T)}function St(P,T,G,K){let J=P.updateRanges;if(J.length===0)e.texSubImage2D(i.TEXTURE_2D,0,0,0,T.width,T.height,G,K,T.data);else{J.sort((rt,vt)=>rt.start-vt.start);let Lt=0;for(let rt=1;rt<J.length;rt++){let vt=J[Lt],zt=J[rt],It=vt.start+vt.count,mt=Ot(zt.start,T.width,4),Xt=Ot(vt.start,T.width,4);zt.start<=It+1&&mt===Xt&&Ot(zt.start+zt.count-1,T.width,4)===mt?vt.count=Math.max(vt.count,zt.start+zt.count-vt.start):(++Lt,J[Lt]=zt)}J.length=Lt+1;let ct=i.getParameter(i.UNPACK_ROW_LENGTH),Ct=i.getParameter(i.UNPACK_SKIP_PIXELS),Rt=i.getParameter(i.UNPACK_SKIP_ROWS);i.pixelStorei(i.UNPACK_ROW_LENGTH,T.width);for(let rt=0,vt=J.length;rt<vt;rt++){let zt=J[rt],It=Math.floor(zt.start/4),mt=Math.ceil(zt.count/4),Xt=It%T.width,B=Math.floor(It/T.width),ot=mt,ut=1;i.pixelStorei(i.UNPACK_SKIP_PIXELS,Xt),i.pixelStorei(i.UNPACK_SKIP_ROWS,B),e.texSubImage2D(i.TEXTURE_2D,0,Xt,B,ot,ut,G,K,T.data)}P.clearUpdateRanges(),i.pixelStorei(i.UNPACK_ROW_LENGTH,ct),i.pixelStorei(i.UNPACK_SKIP_PIXELS,Ct),i.pixelStorei(i.UNPACK_SKIP_ROWS,Rt)}}function q(P,T,G){let K=i.TEXTURE_2D;(T.isDataArrayTexture||T.isCompressedArrayTexture)&&(K=i.TEXTURE_2D_ARRAY),T.isData3DTexture&&(K=i.TEXTURE_3D);let et=At(P,T),J=T.source;e.bindTexture(K,P.__webglTexture,i.TEXTURE0+G);let Lt=n.get(J);if(J.version!==Lt.__version||et===!0){e.activeTexture(i.TEXTURE0+G);let ct=Qt.getPrimaries(Qt.workingColorSpace),Ct=T.colorSpace===qn?null:Qt.getPrimaries(T.colorSpace),Rt=T.colorSpace===qn||ct===Ct?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,T.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,T.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,T.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,Rt);let rt=x(T.image,!1,s.maxTextureSize);rt=ve(T,rt);let vt=r.convert(T.format,T.colorSpace),zt=r.convert(T.type),It=b(T.internalFormat,vt,zt,T.colorSpace,T.isVideoTexture);lt(K,T);let mt,Xt=T.mipmaps,B=T.isVideoTexture!==!0,ot=Lt.__version===void 0||et===!0,ut=J.dataReady,bt=S(T,rt);if(T.isDepthTexture)It=v(T.format===ps,T.type),ot&&(B?e.texStorage2D(i.TEXTURE_2D,1,It,rt.width,rt.height):e.texImage2D(i.TEXTURE_2D,0,It,rt.width,rt.height,0,vt,zt,null));else if(T.isDataTexture)if(Xt.length>0){B&&ot&&e.texStorage2D(i.TEXTURE_2D,bt,It,Xt[0].width,Xt[0].height);for(let it=0,tt=Xt.length;it<tt;it++)mt=Xt[it],B?ut&&e.texSubImage2D(i.TEXTURE_2D,it,0,0,mt.width,mt.height,vt,zt,mt.data):e.texImage2D(i.TEXTURE_2D,it,It,mt.width,mt.height,0,vt,zt,mt.data);T.generateMipmaps=!1}else B?(ot&&e.texStorage2D(i.TEXTURE_2D,bt,It,rt.width,rt.height),ut&&St(T,rt,vt,zt)):e.texImage2D(i.TEXTURE_2D,0,It,rt.width,rt.height,0,vt,zt,rt.data);else if(T.isCompressedTexture)if(T.isCompressedArrayTexture){B&&ot&&e.texStorage3D(i.TEXTURE_2D_ARRAY,bt,It,Xt[0].width,Xt[0].height,rt.depth);for(let it=0,tt=Xt.length;it<tt;it++)if(mt=Xt[it],T.format!==xn)if(vt!==null)if(B){if(ut)if(T.layerUpdates.size>0){let Et=Cc(mt.width,mt.height,T.format,T.type);for(let Ht of T.layerUpdates){let xe=mt.data.subarray(Ht*Et/mt.data.BYTES_PER_ELEMENT,(Ht+1)*Et/mt.data.BYTES_PER_ELEMENT);e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,it,0,0,Ht,mt.width,mt.height,1,vt,xe)}T.clearLayerUpdates()}else e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,it,0,0,0,mt.width,mt.height,rt.depth,vt,mt.data)}else e.compressedTexImage3D(i.TEXTURE_2D_ARRAY,it,It,mt.width,mt.height,rt.depth,0,mt.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else B?ut&&e.texSubImage3D(i.TEXTURE_2D_ARRAY,it,0,0,0,mt.width,mt.height,rt.depth,vt,zt,mt.data):e.texImage3D(i.TEXTURE_2D_ARRAY,it,It,mt.width,mt.height,rt.depth,0,vt,zt,mt.data)}else{B&&ot&&e.texStorage2D(i.TEXTURE_2D,bt,It,Xt[0].width,Xt[0].height);for(let it=0,tt=Xt.length;it<tt;it++)mt=Xt[it],T.format!==xn?vt!==null?B?ut&&e.compressedTexSubImage2D(i.TEXTURE_2D,it,0,0,mt.width,mt.height,vt,mt.data):e.compressedTexImage2D(i.TEXTURE_2D,it,It,mt.width,mt.height,0,mt.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):B?ut&&e.texSubImage2D(i.TEXTURE_2D,it,0,0,mt.width,mt.height,vt,zt,mt.data):e.texImage2D(i.TEXTURE_2D,it,It,mt.width,mt.height,0,vt,zt,mt.data)}else if(T.isDataArrayTexture)if(B){if(ot&&e.texStorage3D(i.TEXTURE_2D_ARRAY,bt,It,rt.width,rt.height,rt.depth),ut)if(T.layerUpdates.size>0){let it=Cc(rt.width,rt.height,T.format,T.type);for(let tt of T.layerUpdates){let Et=rt.data.subarray(tt*it/rt.data.BYTES_PER_ELEMENT,(tt+1)*it/rt.data.BYTES_PER_ELEMENT);e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,tt,rt.width,rt.height,1,vt,zt,Et)}T.clearLayerUpdates()}else e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,0,rt.width,rt.height,rt.depth,vt,zt,rt.data)}else e.texImage3D(i.TEXTURE_2D_ARRAY,0,It,rt.width,rt.height,rt.depth,0,vt,zt,rt.data);else if(T.isData3DTexture)B?(ot&&e.texStorage3D(i.TEXTURE_3D,bt,It,rt.width,rt.height,rt.depth),ut&&e.texSubImage3D(i.TEXTURE_3D,0,0,0,0,rt.width,rt.height,rt.depth,vt,zt,rt.data)):e.texImage3D(i.TEXTURE_3D,0,It,rt.width,rt.height,rt.depth,0,vt,zt,rt.data);else if(T.isFramebufferTexture){if(ot)if(B)e.texStorage2D(i.TEXTURE_2D,bt,It,rt.width,rt.height);else{let it=rt.width,tt=rt.height;for(let Et=0;Et<bt;Et++)e.texImage2D(i.TEXTURE_2D,Et,It,it,tt,0,vt,zt,null),it>>=1,tt>>=1}}else if(Xt.length>0){if(B&&ot){let it=oe(Xt[0]);e.texStorage2D(i.TEXTURE_2D,bt,It,it.width,it.height)}for(let it=0,tt=Xt.length;it<tt;it++)mt=Xt[it],B?ut&&e.texSubImage2D(i.TEXTURE_2D,it,0,0,vt,zt,mt):e.texImage2D(i.TEXTURE_2D,it,It,vt,zt,mt);T.generateMipmaps=!1}else if(B){if(ot){let it=oe(rt);e.texStorage2D(i.TEXTURE_2D,bt,It,it.width,it.height)}ut&&e.texSubImage2D(i.TEXTURE_2D,0,0,0,vt,zt,rt)}else e.texImage2D(i.TEXTURE_2D,0,It,vt,zt,rt);m(T)&&f(K),Lt.__version=J.version,T.onUpdate&&T.onUpdate(T)}P.__version=T.version}function $(P,T,G){if(T.image.length!==6)return;let K=At(P,T),et=T.source;e.bindTexture(i.TEXTURE_CUBE_MAP,P.__webglTexture,i.TEXTURE0+G);let J=n.get(et);if(et.version!==J.__version||K===!0){e.activeTexture(i.TEXTURE0+G);let Lt=Qt.getPrimaries(Qt.workingColorSpace),ct=T.colorSpace===qn?null:Qt.getPrimaries(T.colorSpace),Ct=T.colorSpace===qn||Lt===ct?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,T.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,T.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,T.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,Ct);let Rt=T.isCompressedTexture||T.image[0].isCompressedTexture,rt=T.image[0]&&T.image[0].isDataTexture,vt=[];for(let tt=0;tt<6;tt++)!Rt&&!rt?vt[tt]=x(T.image[tt],!0,s.maxCubemapSize):vt[tt]=rt?T.image[tt].image:T.image[tt],vt[tt]=ve(T,vt[tt]);let zt=vt[0],It=r.convert(T.format,T.colorSpace),mt=r.convert(T.type),Xt=b(T.internalFormat,It,mt,T.colorSpace),B=T.isVideoTexture!==!0,ot=J.__version===void 0||K===!0,ut=et.dataReady,bt=S(T,zt);lt(i.TEXTURE_CUBE_MAP,T);let it;if(Rt){B&&ot&&e.texStorage2D(i.TEXTURE_CUBE_MAP,bt,Xt,zt.width,zt.height);for(let tt=0;tt<6;tt++){it=vt[tt].mipmaps;for(let Et=0;Et<it.length;Et++){let Ht=it[Et];T.format!==xn?It!==null?B?ut&&e.compressedTexSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et,0,0,Ht.width,Ht.height,It,Ht.data):e.compressedTexImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et,Xt,Ht.width,Ht.height,0,Ht.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):B?ut&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et,0,0,Ht.width,Ht.height,It,mt,Ht.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et,Xt,Ht.width,Ht.height,0,It,mt,Ht.data)}}}else{if(it=T.mipmaps,B&&ot){it.length>0&&bt++;let tt=oe(vt[0]);e.texStorage2D(i.TEXTURE_CUBE_MAP,bt,Xt,tt.width,tt.height)}for(let tt=0;tt<6;tt++)if(rt){B?ut&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,0,0,0,vt[tt].width,vt[tt].height,It,mt,vt[tt].data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,0,Xt,vt[tt].width,vt[tt].height,0,It,mt,vt[tt].data);for(let Et=0;Et<it.length;Et++){let xe=it[Et].image[tt].image;B?ut&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et+1,0,0,xe.width,xe.height,It,mt,xe.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et+1,Xt,xe.width,xe.height,0,It,mt,xe.data)}}else{B?ut&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,0,0,0,It,mt,vt[tt]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,0,Xt,It,mt,vt[tt]);for(let Et=0;Et<it.length;Et++){let Ht=it[Et];B?ut&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et+1,0,0,It,mt,Ht.image[tt]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+tt,Et+1,Xt,It,mt,Ht.image[tt])}}}m(T)&&f(i.TEXTURE_CUBE_MAP),J.__version=et.version,T.onUpdate&&T.onUpdate(T)}P.__version=T.version}function at(P,T,G,K,et,J){let Lt=r.convert(G.format,G.colorSpace),ct=r.convert(G.type),Ct=b(G.internalFormat,Lt,ct,G.colorSpace),Rt=n.get(T),rt=n.get(G);if(rt.__renderTarget=T,!Rt.__hasExternalTextures){let vt=Math.max(1,T.width>>J),zt=Math.max(1,T.height>>J);et===i.TEXTURE_3D||et===i.TEXTURE_2D_ARRAY?e.texImage3D(et,J,Ct,vt,zt,T.depth,0,Lt,ct,null):e.texImage2D(et,J,Ct,vt,zt,0,Lt,ct,null)}e.bindFramebuffer(i.FRAMEBUFFER,P),yt(T)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,K,et,rt.__webglTexture,0,ne(T)):(et===i.TEXTURE_2D||et>=i.TEXTURE_CUBE_MAP_POSITIVE_X&&et<=i.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&i.framebufferTexture2D(i.FRAMEBUFFER,K,et,rt.__webglTexture,J),e.bindFramebuffer(i.FRAMEBUFFER,null)}function ht(P,T,G){if(i.bindRenderbuffer(i.RENDERBUFFER,P),T.depthBuffer){let K=T.depthTexture,et=K&&K.isDepthTexture?K.type:null,J=v(T.stencilBuffer,et),Lt=T.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,ct=ne(T);yt(T)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,ct,J,T.width,T.height):G?i.renderbufferStorageMultisample(i.RENDERBUFFER,ct,J,T.width,T.height):i.renderbufferStorage(i.RENDERBUFFER,J,T.width,T.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,Lt,i.RENDERBUFFER,P)}else{let K=T.textures;for(let et=0;et<K.length;et++){let J=K[et],Lt=r.convert(J.format,J.colorSpace),ct=r.convert(J.type),Ct=b(J.internalFormat,Lt,ct,J.colorSpace),Rt=ne(T);G&&yt(T)===!1?i.renderbufferStorageMultisample(i.RENDERBUFFER,Rt,Ct,T.width,T.height):yt(T)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,Rt,Ct,T.width,T.height):i.renderbufferStorage(i.RENDERBUFFER,Ct,T.width,T.height)}}i.bindRenderbuffer(i.RENDERBUFFER,null)}function dt(P,T){if(T&&T.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(e.bindFramebuffer(i.FRAMEBUFFER,P),!(T.depthTexture&&T.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");let K=n.get(T.depthTexture);K.__renderTarget=T,(!K.__webglTexture||T.depthTexture.image.width!==T.width||T.depthTexture.image.height!==T.height)&&(T.depthTexture.image.width=T.width,T.depthTexture.image.height=T.height,T.depthTexture.needsUpdate=!0),O(T.depthTexture,0);let et=K.__webglTexture,J=ne(T);if(T.depthTexture.format===rs)yt(T)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,et,0,J):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,et,0);else if(T.depthTexture.format===ps)yt(T)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,et,0,J):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,et,0);else throw new Error("Unknown depthTexture format")}function Pt(P){let T=n.get(P),G=P.isWebGLCubeRenderTarget===!0;if(T.__boundDepthTexture!==P.depthTexture){let K=P.depthTexture;if(T.__depthDisposeCallback&&T.__depthDisposeCallback(),K){let et=()=>{delete T.__boundDepthTexture,delete T.__depthDisposeCallback,K.removeEventListener("dispose",et)};K.addEventListener("dispose",et),T.__depthDisposeCallback=et}T.__boundDepthTexture=K}if(P.depthTexture&&!T.__autoAllocateDepthBuffer){if(G)throw new Error("target.depthTexture not supported in Cube render targets");let K=P.texture.mipmaps;K&&K.length>0?dt(T.__webglFramebuffer[0],P):dt(T.__webglFramebuffer,P)}else if(G){T.__webglDepthbuffer=[];for(let K=0;K<6;K++)if(e.bindFramebuffer(i.FRAMEBUFFER,T.__webglFramebuffer[K]),T.__webglDepthbuffer[K]===void 0)T.__webglDepthbuffer[K]=i.createRenderbuffer(),ht(T.__webglDepthbuffer[K],P,!1);else{let et=P.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,J=T.__webglDepthbuffer[K];i.bindRenderbuffer(i.RENDERBUFFER,J),i.framebufferRenderbuffer(i.FRAMEBUFFER,et,i.RENDERBUFFER,J)}}else{let K=P.texture.mipmaps;if(K&&K.length>0?e.bindFramebuffer(i.FRAMEBUFFER,T.__webglFramebuffer[0]):e.bindFramebuffer(i.FRAMEBUFFER,T.__webglFramebuffer),T.__webglDepthbuffer===void 0)T.__webglDepthbuffer=i.createRenderbuffer(),ht(T.__webglDepthbuffer,P,!1);else{let et=P.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,J=T.__webglDepthbuffer;i.bindRenderbuffer(i.RENDERBUFFER,J),i.framebufferRenderbuffer(i.FRAMEBUFFER,et,i.RENDERBUFFER,J)}}e.bindFramebuffer(i.FRAMEBUFFER,null)}function te(P,T,G){let K=n.get(P);T!==void 0&&at(K.__webglFramebuffer,P,P.texture,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,0),G!==void 0&&Pt(P)}function D(P){let T=P.texture,G=n.get(P),K=n.get(T);P.addEventListener("dispose",C);let et=P.textures,J=P.isWebGLCubeRenderTarget===!0,Lt=et.length>1;if(Lt||(K.__webglTexture===void 0&&(K.__webglTexture=i.createTexture()),K.__version=T.version,o.memory.textures++),J){G.__webglFramebuffer=[];for(let ct=0;ct<6;ct++)if(T.mipmaps&&T.mipmaps.length>0){G.__webglFramebuffer[ct]=[];for(let Ct=0;Ct<T.mipmaps.length;Ct++)G.__webglFramebuffer[ct][Ct]=i.createFramebuffer()}else G.__webglFramebuffer[ct]=i.createFramebuffer()}else{if(T.mipmaps&&T.mipmaps.length>0){G.__webglFramebuffer=[];for(let ct=0;ct<T.mipmaps.length;ct++)G.__webglFramebuffer[ct]=i.createFramebuffer()}else G.__webglFramebuffer=i.createFramebuffer();if(Lt)for(let ct=0,Ct=et.length;ct<Ct;ct++){let Rt=n.get(et[ct]);Rt.__webglTexture===void 0&&(Rt.__webglTexture=i.createTexture(),o.memory.textures++)}if(P.samples>0&&yt(P)===!1){G.__webglMultisampledFramebuffer=i.createFramebuffer(),G.__webglColorRenderbuffer=[],e.bindFramebuffer(i.FRAMEBUFFER,G.__webglMultisampledFramebuffer);for(let ct=0;ct<et.length;ct++){let Ct=et[ct];G.__webglColorRenderbuffer[ct]=i.createRenderbuffer(),i.bindRenderbuffer(i.RENDERBUFFER,G.__webglColorRenderbuffer[ct]);let Rt=r.convert(Ct.format,Ct.colorSpace),rt=r.convert(Ct.type),vt=b(Ct.internalFormat,Rt,rt,Ct.colorSpace,P.isXRRenderTarget===!0),zt=ne(P);i.renderbufferStorageMultisample(i.RENDERBUFFER,zt,vt,P.width,P.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+ct,i.RENDERBUFFER,G.__webglColorRenderbuffer[ct])}i.bindRenderbuffer(i.RENDERBUFFER,null),P.depthBuffer&&(G.__webglDepthRenderbuffer=i.createRenderbuffer(),ht(G.__webglDepthRenderbuffer,P,!0)),e.bindFramebuffer(i.FRAMEBUFFER,null)}}if(J){e.bindTexture(i.TEXTURE_CUBE_MAP,K.__webglTexture),lt(i.TEXTURE_CUBE_MAP,T);for(let ct=0;ct<6;ct++)if(T.mipmaps&&T.mipmaps.length>0)for(let Ct=0;Ct<T.mipmaps.length;Ct++)at(G.__webglFramebuffer[ct][Ct],P,T,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+ct,Ct);else at(G.__webglFramebuffer[ct],P,T,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+ct,0);m(T)&&f(i.TEXTURE_CUBE_MAP),e.unbindTexture()}else if(Lt){for(let ct=0,Ct=et.length;ct<Ct;ct++){let Rt=et[ct],rt=n.get(Rt),vt=i.TEXTURE_2D;(P.isWebGL3DRenderTarget||P.isWebGLArrayRenderTarget)&&(vt=P.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(vt,rt.__webglTexture),lt(vt,Rt),at(G.__webglFramebuffer,P,Rt,i.COLOR_ATTACHMENT0+ct,vt,0),m(Rt)&&f(vt)}e.unbindTexture()}else{let ct=i.TEXTURE_2D;if((P.isWebGL3DRenderTarget||P.isWebGLArrayRenderTarget)&&(ct=P.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(ct,K.__webglTexture),lt(ct,T),T.mipmaps&&T.mipmaps.length>0)for(let Ct=0;Ct<T.mipmaps.length;Ct++)at(G.__webglFramebuffer[Ct],P,T,i.COLOR_ATTACHMENT0,ct,Ct);else at(G.__webglFramebuffer,P,T,i.COLOR_ATTACHMENT0,ct,0);m(T)&&f(ct),e.unbindTexture()}P.depthBuffer&&Pt(P)}function Wt(P){let T=P.textures;for(let G=0,K=T.length;G<K;G++){let et=T[G];if(m(et)){let J=y(P),Lt=n.get(et).__webglTexture;e.bindTexture(J,Lt),f(J),e.unbindTexture()}}}let Ut=[],Ft=[];function gt(P){if(P.samples>0){if(yt(P)===!1){let T=P.textures,G=P.width,K=P.height,et=i.COLOR_BUFFER_BIT,J=P.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,Lt=n.get(P),ct=T.length>1;if(ct)for(let Rt=0;Rt<T.length;Rt++)e.bindFramebuffer(i.FRAMEBUFFER,Lt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+Rt,i.RENDERBUFFER,null),e.bindFramebuffer(i.FRAMEBUFFER,Lt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+Rt,i.TEXTURE_2D,null,0);e.bindFramebuffer(i.READ_FRAMEBUFFER,Lt.__webglMultisampledFramebuffer);let Ct=P.texture.mipmaps;Ct&&Ct.length>0?e.bindFramebuffer(i.DRAW_FRAMEBUFFER,Lt.__webglFramebuffer[0]):e.bindFramebuffer(i.DRAW_FRAMEBUFFER,Lt.__webglFramebuffer);for(let Rt=0;Rt<T.length;Rt++){if(P.resolveDepthBuffer&&(P.depthBuffer&&(et|=i.DEPTH_BUFFER_BIT),P.stencilBuffer&&P.resolveStencilBuffer&&(et|=i.STENCIL_BUFFER_BIT)),ct){i.framebufferRenderbuffer(i.READ_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.RENDERBUFFER,Lt.__webglColorRenderbuffer[Rt]);let rt=n.get(T[Rt]).__webglTexture;i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,rt,0)}i.blitFramebuffer(0,0,G,K,0,0,G,K,et,i.NEAREST),c===!0&&(Ut.length=0,Ft.length=0,Ut.push(i.COLOR_ATTACHMENT0+Rt),P.depthBuffer&&P.resolveDepthBuffer===!1&&(Ut.push(J),Ft.push(J),i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,Ft)),i.invalidateFramebuffer(i.READ_FRAMEBUFFER,Ut))}if(e.bindFramebuffer(i.READ_FRAMEBUFFER,null),e.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),ct)for(let Rt=0;Rt<T.length;Rt++){e.bindFramebuffer(i.FRAMEBUFFER,Lt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+Rt,i.RENDERBUFFER,Lt.__webglColorRenderbuffer[Rt]);let rt=n.get(T[Rt]).__webglTexture;e.bindFramebuffer(i.FRAMEBUFFER,Lt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+Rt,i.TEXTURE_2D,rt,0)}e.bindFramebuffer(i.DRAW_FRAMEBUFFER,Lt.__webglMultisampledFramebuffer)}else if(P.depthBuffer&&P.resolveDepthBuffer===!1&&c){let T=P.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,[T])}}}function ne(P){return Math.min(s.maxSamples,P.samples)}function yt(P){let T=n.get(P);return P.samples>0&&t.has("WEBGL_multisampled_render_to_texture")===!0&&T.__useRenderToTexture!==!1}function Vt(P){let T=o.render.frame;u.get(P)!==T&&(u.set(P,T),P.update())}function ve(P,T){let G=P.colorSpace,K=P.format,et=P.type;return P.isCompressedTexture===!0||P.isVideoTexture===!0||G!==Ei&&G!==qn&&(Qt.getTransfer(G)===ae?(K!==xn||et!==In)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",G)),T}function oe(P){return typeof HTMLImageElement<"u"&&P instanceof HTMLImageElement?(l.width=P.naturalWidth||P.width,l.height=P.naturalHeight||P.height):typeof VideoFrame<"u"&&P instanceof VideoFrame?(l.width=P.displayWidth,l.height=P.displayHeight):(l.width=P.width,l.height=P.height),l}this.allocateTextureUnit=U,this.resetTextureUnits=R,this.setTexture2D=O,this.setTexture2DArray=L,this.setTexture3D=z,this.setTextureCube=N,this.rebindTextures=te,this.setupRenderTarget=D,this.updateRenderTargetMipmap=Wt,this.updateMultisampleRenderTarget=gt,this.setupDepthRenderbuffer=Pt,this.setupFrameBufferTexture=at,this.useMultisampledRTT=yt}function xg(i,t){function e(n,s=qn){let r,o=Qt.getTransfer(s);if(n===In)return i.UNSIGNED_BYTE;if(n===Co)return i.UNSIGNED_SHORT_4_4_4_4;if(n===Ro)return i.UNSIGNED_SHORT_5_5_5_1;if(n===gc)return i.UNSIGNED_INT_5_9_9_9_REV;if(n===xc)return i.UNSIGNED_INT_10F_11F_11F_REV;if(n===pc)return i.BYTE;if(n===mc)return i.SHORT;if(n===us)return i.UNSIGNED_SHORT;if(n===Ao)return i.INT;if(n===hi)return i.UNSIGNED_INT;if(n===bn)return i.FLOAT;if(n===ds)return i.HALF_FLOAT;if(n===vc)return i.ALPHA;if(n===_c)return i.RGB;if(n===xn)return i.RGBA;if(n===rs)return i.DEPTH_COMPONENT;if(n===ps)return i.DEPTH_STENCIL;if(n===Io)return i.RED;if(n===Po)return i.RED_INTEGER;if(n===yc)return i.RG;if(n===Lo)return i.RG_INTEGER;if(n===Do)return i.RGBA_INTEGER;if(n===Qs||n===tr||n===er||n===nr)if(o===ae)if(r=t.get("WEBGL_compressed_texture_s3tc_srgb"),r!==null){if(n===Qs)return r.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===tr)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===er)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===nr)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(r=t.get("WEBGL_compressed_texture_s3tc"),r!==null){if(n===Qs)return r.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===tr)return r.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===er)return r.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===nr)return r.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===Uo||n===Fo||n===No||n===Oo)if(r=t.get("WEBGL_compressed_texture_pvrtc"),r!==null){if(n===Uo)return r.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===Fo)return r.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===No)return r.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===Oo)return r.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===Bo||n===zo||n===ko)if(r=t.get("WEBGL_compressed_texture_etc"),r!==null){if(n===Bo||n===zo)return o===ae?r.COMPRESSED_SRGB8_ETC2:r.COMPRESSED_RGB8_ETC2;if(n===ko)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:r.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(n===Vo||n===Ho||n===Go||n===Wo||n===Xo||n===qo||n===Yo||n===Zo||n===$o||n===Jo||n===Ko||n===jo||n===Qo||n===ta)if(r=t.get("WEBGL_compressed_texture_astc"),r!==null){if(n===Vo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:r.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===Ho)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:r.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===Go)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:r.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===Wo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:r.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===Xo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:r.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===qo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:r.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===Yo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:r.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===Zo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:r.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===$o)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:r.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===Jo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:r.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===Ko)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:r.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===jo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:r.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===Qo)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:r.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===ta)return o===ae?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:r.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===ea||n===na||n===ia)if(r=t.get("EXT_texture_compression_bptc"),r!==null){if(n===ea)return o===ae?r.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:r.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===na)return r.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===ia)return r.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===sa||n===ra||n===oa||n===aa)if(r=t.get("EXT_texture_compression_rgtc"),r!==null){if(n===sa)return r.COMPRESSED_RED_RGTC1_EXT;if(n===ra)return r.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===oa)return r.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===aa)return r.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===fs?i.UNSIGNED_INT_24_8:i[n]!==void 0?i[n]:null}return{convert:e}}var vg=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,_g=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`,Vc=class{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(t,e){if(this.texture===null){let n=new Zs(t.texture);(t.depthNear!==e.depthNear||t.depthFar!==e.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=n}}getMesh(t){if(this.texture!==null&&this.mesh===null){let e=t.cameras[0].viewport,n=new Jt({vertexShader:vg,fragmentShader:_g,uniforms:{depthColor:{value:this.texture},depthWidth:{value:e.z},depthHeight:{value:e.w}}});this.mesh=new Te(new Gn(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}},Hc=class extends Hn{constructor(t,e){super();let n=this,s=null,r=1,o=null,a="local-floor",c=1,l=null,u=null,h=null,d=null,p=null,g=null,x=typeof XRWebGLBinding<"u",m=new Vc,f={},y=e.getContextAttributes(),b=null,v=null,S=[],w=[],C=new $t,I=null,M=new ke;M.viewport=new ue;let _=new ke;_.viewport=new ue;let E=[M,_],R=new go,U=null,F=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(q){let $=S[q];return $===void 0&&($=new ls,S[q]=$),$.getTargetRaySpace()},this.getControllerGrip=function(q){let $=S[q];return $===void 0&&($=new ls,S[q]=$),$.getGripSpace()},this.getHand=function(q){let $=S[q];return $===void 0&&($=new ls,S[q]=$),$.getHandSpace()};function O(q){let $=w.indexOf(q.inputSource);if($===-1)return;let at=S[$];at!==void 0&&(at.update(q.inputSource,q.frame,l||o),at.dispatchEvent({type:q.type,data:q.inputSource}))}function L(){s.removeEventListener("select",O),s.removeEventListener("selectstart",O),s.removeEventListener("selectend",O),s.removeEventListener("squeeze",O),s.removeEventListener("squeezestart",O),s.removeEventListener("squeezeend",O),s.removeEventListener("end",L),s.removeEventListener("inputsourceschange",z);for(let q=0;q<S.length;q++){let $=w[q];$!==null&&(w[q]=null,S[q].disconnect($))}U=null,F=null,m.reset();for(let q in f)delete f[q];t.setRenderTarget(b),p=null,d=null,h=null,s=null,v=null,St.stop(),n.isPresenting=!1,t.setPixelRatio(I),t.setSize(C.width,C.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(q){r=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(q){a=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return l||o},this.setReferenceSpace=function(q){l=q},this.getBaseLayer=function(){return d!==null?d:p},this.getBinding=function(){return h===null&&x&&(h=new XRWebGLBinding(s,e)),h},this.getFrame=function(){return g},this.getSession=function(){return s},this.setSession=async function(q){if(s=q,s!==null){if(b=t.getRenderTarget(),s.addEventListener("select",O),s.addEventListener("selectstart",O),s.addEventListener("selectend",O),s.addEventListener("squeeze",O),s.addEventListener("squeezestart",O),s.addEventListener("squeezeend",O),s.addEventListener("end",L),s.addEventListener("inputsourceschange",z),y.xrCompatible!==!0&&await e.makeXRCompatible(),I=t.getPixelRatio(),t.getSize(C),x&&"createProjectionLayer"in XRWebGLBinding.prototype){let at=null,ht=null,dt=null;y.depth&&(dt=y.stencil?e.DEPTH24_STENCIL8:e.DEPTH_COMPONENT24,at=y.stencil?ps:rs,ht=y.stencil?fs:hi);let Pt={colorFormat:e.RGBA8,depthFormat:dt,scaleFactor:r};h=this.getBinding(),d=h.createProjectionLayer(Pt),s.updateRenderState({layers:[d]}),t.setPixelRatio(1),t.setSize(d.textureWidth,d.textureHeight,!1),v=new En(d.textureWidth,d.textureHeight,{format:xn,type:In,depthTexture:new Ys(d.textureWidth,d.textureHeight,ht,void 0,void 0,void 0,void 0,void 0,void 0,at),stencilBuffer:y.stencil,colorSpace:t.outputColorSpace,samples:y.antialias?4:0,resolveDepthBuffer:d.ignoreDepthValues===!1,resolveStencilBuffer:d.ignoreDepthValues===!1})}else{let at={antialias:y.antialias,alpha:!0,depth:y.depth,stencil:y.stencil,framebufferScaleFactor:r};p=new XRWebGLLayer(s,e,at),s.updateRenderState({baseLayer:p}),t.setPixelRatio(1),t.setSize(p.framebufferWidth,p.framebufferHeight,!1),v=new En(p.framebufferWidth,p.framebufferHeight,{format:xn,type:In,colorSpace:t.outputColorSpace,stencilBuffer:y.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}v.isXRRenderTarget=!0,this.setFoveation(c),l=null,o=await s.requestReferenceSpace(a),St.setContext(s),St.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(s!==null)return s.environmentBlendMode},this.getDepthTexture=function(){return m.getDepthTexture()};function z(q){for(let $=0;$<q.removed.length;$++){let at=q.removed[$],ht=w.indexOf(at);ht>=0&&(w[ht]=null,S[ht].disconnect(at))}for(let $=0;$<q.added.length;$++){let at=q.added[$],ht=w.indexOf(at);if(ht===-1){for(let Pt=0;Pt<S.length;Pt++)if(Pt>=w.length){w.push(at),ht=Pt;break}else if(w[Pt]===null){w[Pt]=at,ht=Pt;break}if(ht===-1)break}let dt=S[ht];dt&&dt.connect(at)}}let N=new H,Y=new H;function j(q,$,at){N.setFromMatrixPosition($.matrixWorld),Y.setFromMatrixPosition(at.matrixWorld);let ht=N.distanceTo(Y),dt=$.projectionMatrix.elements,Pt=at.projectionMatrix.elements,te=dt[14]/(dt[10]-1),D=dt[14]/(dt[10]+1),Wt=(dt[9]+1)/dt[5],Ut=(dt[9]-1)/dt[5],Ft=(dt[8]-1)/dt[0],gt=(Pt[8]+1)/Pt[0],ne=te*Ft,yt=te*gt,Vt=ht/(-Ft+gt),ve=Vt*-Ft;if($.matrixWorld.decompose(q.position,q.quaternion,q.scale),q.translateX(ve),q.translateZ(Vt),q.matrixWorld.compose(q.position,q.quaternion,q.scale),q.matrixWorldInverse.copy(q.matrixWorld).invert(),dt[10]===-1)q.projectionMatrix.copy($.projectionMatrix),q.projectionMatrixInverse.copy($.projectionMatrixInverse);else{let oe=te+Vt,P=D+Vt,T=ne-ve,G=yt+(ht-ve),K=Wt*D/P*oe,et=Ut*D/P*oe;q.projectionMatrix.makePerspective(T,G,K,et,oe,P),q.projectionMatrixInverse.copy(q.projectionMatrix).invert()}}function Z(q,$){$===null?q.matrixWorld.copy(q.matrix):q.matrixWorld.multiplyMatrices($.matrixWorld,q.matrix),q.matrixWorldInverse.copy(q.matrixWorld).invert()}this.updateCamera=function(q){if(s===null)return;let $=q.near,at=q.far;m.texture!==null&&(m.depthNear>0&&($=m.depthNear),m.depthFar>0&&(at=m.depthFar)),R.near=_.near=M.near=$,R.far=_.far=M.far=at,(U!==R.near||F!==R.far)&&(s.updateRenderState({depthNear:R.near,depthFar:R.far}),U=R.near,F=R.far),R.layers.mask=q.layers.mask|6,M.layers.mask=R.layers.mask&3,_.layers.mask=R.layers.mask&5;let ht=q.parent,dt=R.cameras;Z(R,ht);for(let Pt=0;Pt<dt.length;Pt++)Z(dt[Pt],ht);dt.length===2?j(R,M,_):R.projectionMatrix.copy(M.projectionMatrix),lt(q,R,ht)};function lt(q,$,at){at===null?q.matrix.copy($.matrixWorld):(q.matrix.copy(at.matrixWorld),q.matrix.invert(),q.matrix.multiply($.matrixWorld)),q.matrix.decompose(q.position,q.quaternion,q.scale),q.updateMatrixWorld(!0),q.projectionMatrix.copy($.projectionMatrix),q.projectionMatrixInverse.copy($.projectionMatrixInverse),q.isPerspectiveCamera&&(q.fov=Zr*2*Math.atan(1/q.projectionMatrix.elements[5]),q.zoom=1)}this.getCamera=function(){return R},this.getFoveation=function(){if(!(d===null&&p===null))return c},this.setFoveation=function(q){c=q,d!==null&&(d.fixedFoveation=q),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=q)},this.hasDepthSensing=function(){return m.texture!==null},this.getDepthSensingMesh=function(){return m.getMesh(R)},this.getCameraTexture=function(q){return f[q]};let At=null;function Ot(q,$){if(u=$.getViewerPose(l||o),g=$,u!==null){let at=u.views;p!==null&&(t.setRenderTargetFramebuffer(v,p.framebuffer),t.setRenderTarget(v));let ht=!1;at.length!==R.cameras.length&&(R.cameras.length=0,ht=!0);for(let D=0;D<at.length;D++){let Wt=at[D],Ut=null;if(p!==null)Ut=p.getViewport(Wt);else{let gt=h.getViewSubImage(d,Wt);Ut=gt.viewport,D===0&&(t.setRenderTargetTextures(v,gt.colorTexture,gt.depthStencilTexture),t.setRenderTarget(v))}let Ft=E[D];Ft===void 0&&(Ft=new ke,Ft.layers.enable(D),Ft.viewport=new ue,E[D]=Ft),Ft.matrix.fromArray(Wt.transform.matrix),Ft.matrix.decompose(Ft.position,Ft.quaternion,Ft.scale),Ft.projectionMatrix.fromArray(Wt.projectionMatrix),Ft.projectionMatrixInverse.copy(Ft.projectionMatrix).invert(),Ft.viewport.set(Ut.x,Ut.y,Ut.width,Ut.height),D===0&&(R.matrix.copy(Ft.matrix),R.matrix.decompose(R.position,R.quaternion,R.scale)),ht===!0&&R.cameras.push(Ft)}let dt=s.enabledFeatures;if(dt&&dt.includes("depth-sensing")&&s.depthUsage=="gpu-optimized"&&x){h=n.getBinding();let D=h.getDepthInformation(at[0]);D&&D.isValid&&D.texture&&m.init(D,s.renderState)}if(dt&&dt.includes("camera-access")&&x){t.state.unbindTexture(),h=n.getBinding();for(let D=0;D<at.length;D++){let Wt=at[D].camera;if(Wt){let Ut=f[Wt];Ut||(Ut=new Zs,f[Wt]=Ut);let Ft=h.getCameraImage(Wt);Ut.sourceTexture=Ft}}}}for(let at=0;at<S.length;at++){let ht=w[at],dt=S[at];ht!==null&&dt!==void 0&&dt.update(ht,$,l||o)}At&&At(q,$),$.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:$}),g=null}let St=new nu;St.setAnimationLoop(Ot),this.setAnimationLoop=function(q){At=q},this.dispose=function(){}}},Fi=new Cn,yg=new jt;function Mg(i,t){function e(m,f){m.matrixAutoUpdate===!0&&m.updateMatrix(),f.value.copy(m.matrix)}function n(m,f){f.color.getRGB(m.fogColor.value,wc(i)),f.isFog?(m.fogNear.value=f.near,m.fogFar.value=f.far):f.isFogExp2&&(m.fogDensity.value=f.density)}function s(m,f,y,b,v){f.isMeshBasicMaterial||f.isMeshLambertMaterial?r(m,f):f.isMeshToonMaterial?(r(m,f),h(m,f)):f.isMeshPhongMaterial?(r(m,f),u(m,f)):f.isMeshStandardMaterial?(r(m,f),d(m,f),f.isMeshPhysicalMaterial&&p(m,f,v)):f.isMeshMatcapMaterial?(r(m,f),g(m,f)):f.isMeshDepthMaterial?r(m,f):f.isMeshDistanceMaterial?(r(m,f),x(m,f)):f.isMeshNormalMaterial?r(m,f):f.isLineBasicMaterial?(o(m,f),f.isLineDashedMaterial&&a(m,f)):f.isPointsMaterial?c(m,f,y,b):f.isSpriteMaterial?l(m,f):f.isShadowMaterial?(m.color.value.copy(f.color),m.opacity.value=f.opacity):f.isShaderMaterial&&(f.uniformsNeedUpdate=!1)}function r(m,f){m.opacity.value=f.opacity,f.color&&m.diffuse.value.copy(f.color),f.emissive&&m.emissive.value.copy(f.emissive).multiplyScalar(f.emissiveIntensity),f.map&&(m.map.value=f.map,e(f.map,m.mapTransform)),f.alphaMap&&(m.alphaMap.value=f.alphaMap,e(f.alphaMap,m.alphaMapTransform)),f.bumpMap&&(m.bumpMap.value=f.bumpMap,e(f.bumpMap,m.bumpMapTransform),m.bumpScale.value=f.bumpScale,f.side===Ke&&(m.bumpScale.value*=-1)),f.normalMap&&(m.normalMap.value=f.normalMap,e(f.normalMap,m.normalMapTransform),m.normalScale.value.copy(f.normalScale),f.side===Ke&&m.normalScale.value.negate()),f.displacementMap&&(m.displacementMap.value=f.displacementMap,e(f.displacementMap,m.displacementMapTransform),m.displacementScale.value=f.displacementScale,m.displacementBias.value=f.displacementBias),f.emissiveMap&&(m.emissiveMap.value=f.emissiveMap,e(f.emissiveMap,m.emissiveMapTransform)),f.specularMap&&(m.specularMap.value=f.specularMap,e(f.specularMap,m.specularMapTransform)),f.alphaTest>0&&(m.alphaTest.value=f.alphaTest);let y=t.get(f),b=y.envMap,v=y.envMapRotation;b&&(m.envMap.value=b,Fi.copy(v),Fi.x*=-1,Fi.y*=-1,Fi.z*=-1,b.isCubeTexture&&b.isRenderTargetTexture===!1&&(Fi.y*=-1,Fi.z*=-1),m.envMapRotation.value.setFromMatrix4(yg.makeRotationFromEuler(Fi)),m.flipEnvMap.value=b.isCubeTexture&&b.isRenderTargetTexture===!1?-1:1,m.reflectivity.value=f.reflectivity,m.ior.value=f.ior,m.refractionRatio.value=f.refractionRatio),f.lightMap&&(m.lightMap.value=f.lightMap,m.lightMapIntensity.value=f.lightMapIntensity,e(f.lightMap,m.lightMapTransform)),f.aoMap&&(m.aoMap.value=f.aoMap,m.aoMapIntensity.value=f.aoMapIntensity,e(f.aoMap,m.aoMapTransform))}function o(m,f){m.diffuse.value.copy(f.color),m.opacity.value=f.opacity,f.map&&(m.map.value=f.map,e(f.map,m.mapTransform))}function a(m,f){m.dashSize.value=f.dashSize,m.totalSize.value=f.dashSize+f.gapSize,m.scale.value=f.scale}function c(m,f,y,b){m.diffuse.value.copy(f.color),m.opacity.value=f.opacity,m.size.value=f.size*y,m.scale.value=b*.5,f.map&&(m.map.value=f.map,e(f.map,m.uvTransform)),f.alphaMap&&(m.alphaMap.value=f.alphaMap,e(f.alphaMap,m.alphaMapTransform)),f.alphaTest>0&&(m.alphaTest.value=f.alphaTest)}function l(m,f){m.diffuse.value.copy(f.color),m.opacity.value=f.opacity,m.rotation.value=f.rotation,f.map&&(m.map.value=f.map,e(f.map,m.mapTransform)),f.alphaMap&&(m.alphaMap.value=f.alphaMap,e(f.alphaMap,m.alphaMapTransform)),f.alphaTest>0&&(m.alphaTest.value=f.alphaTest)}function u(m,f){m.specular.value.copy(f.specular),m.shininess.value=Math.max(f.shininess,1e-4)}function h(m,f){f.gradientMap&&(m.gradientMap.value=f.gradientMap)}function d(m,f){m.metalness.value=f.metalness,f.metalnessMap&&(m.metalnessMap.value=f.metalnessMap,e(f.metalnessMap,m.metalnessMapTransform)),m.roughness.value=f.roughness,f.roughnessMap&&(m.roughnessMap.value=f.roughnessMap,e(f.roughnessMap,m.roughnessMapTransform)),f.envMap&&(m.envMapIntensity.value=f.envMapIntensity)}function p(m,f,y){m.ior.value=f.ior,f.sheen>0&&(m.sheenColor.value.copy(f.sheenColor).multiplyScalar(f.sheen),m.sheenRoughness.value=f.sheenRoughness,f.sheenColorMap&&(m.sheenColorMap.value=f.sheenColorMap,e(f.sheenColorMap,m.sheenColorMapTransform)),f.sheenRoughnessMap&&(m.sheenRoughnessMap.value=f.sheenRoughnessMap,e(f.sheenRoughnessMap,m.sheenRoughnessMapTransform))),f.clearcoat>0&&(m.clearcoat.value=f.clearcoat,m.clearcoatRoughness.value=f.clearcoatRoughness,f.clearcoatMap&&(m.clearcoatMap.value=f.clearcoatMap,e(f.clearcoatMap,m.clearcoatMapTransform)),f.clearcoatRoughnessMap&&(m.clearcoatRoughnessMap.value=f.clearcoatRoughnessMap,e(f.clearcoatRoughnessMap,m.clearcoatRoughnessMapTransform)),f.clearcoatNormalMap&&(m.clearcoatNormalMap.value=f.clearcoatNormalMap,e(f.clearcoatNormalMap,m.clearcoatNormalMapTransform),m.clearcoatNormalScale.value.copy(f.clearcoatNormalScale),f.side===Ke&&m.clearcoatNormalScale.value.negate())),f.dispersion>0&&(m.dispersion.value=f.dispersion),f.iridescence>0&&(m.iridescence.value=f.iridescence,m.iridescenceIOR.value=f.iridescenceIOR,m.iridescenceThicknessMinimum.value=f.iridescenceThicknessRange[0],m.iridescenceThicknessMaximum.value=f.iridescenceThicknessRange[1],f.iridescenceMap&&(m.iridescenceMap.value=f.iridescenceMap,e(f.iridescenceMap,m.iridescenceMapTransform)),f.iridescenceThicknessMap&&(m.iridescenceThicknessMap.value=f.iridescenceThicknessMap,e(f.iridescenceThicknessMap,m.iridescenceThicknessMapTransform))),f.transmission>0&&(m.transmission.value=f.transmission,m.transmissionSamplerMap.value=y.texture,m.transmissionSamplerSize.value.set(y.width,y.height),f.transmissionMap&&(m.transmissionMap.value=f.transmissionMap,e(f.transmissionMap,m.transmissionMapTransform)),m.thickness.value=f.thickness,f.thicknessMap&&(m.thicknessMap.value=f.thicknessMap,e(f.thicknessMap,m.thicknessMapTransform)),m.attenuationDistance.value=f.attenuationDistance,m.attenuationColor.value.copy(f.attenuationColor)),f.anisotropy>0&&(m.anisotropyVector.value.set(f.anisotropy*Math.cos(f.anisotropyRotation),f.anisotropy*Math.sin(f.anisotropyRotation)),f.anisotropyMap&&(m.anisotropyMap.value=f.anisotropyMap,e(f.anisotropyMap,m.anisotropyMapTransform))),m.specularIntensity.value=f.specularIntensity,m.specularColor.value.copy(f.specularColor),f.specularColorMap&&(m.specularColorMap.value=f.specularColorMap,e(f.specularColorMap,m.specularColorMapTransform)),f.specularIntensityMap&&(m.specularIntensityMap.value=f.specularIntensityMap,e(f.specularIntensityMap,m.specularIntensityMapTransform))}function g(m,f){f.matcap&&(m.matcap.value=f.matcap)}function x(m,f){let y=t.get(f).light;m.referencePosition.value.setFromMatrixPosition(y.matrixWorld),m.nearDistance.value=y.shadow.camera.near,m.farDistance.value=y.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:s}}function bg(i,t,e,n){let s={},r={},o=[],a=i.getParameter(i.MAX_UNIFORM_BUFFER_BINDINGS);function c(y,b){let v=b.program;n.uniformBlockBinding(y,v)}function l(y,b){let v=s[y.id];v===void 0&&(g(y),v=u(y),s[y.id]=v,y.addEventListener("dispose",m));let S=b.program;n.updateUBOMapping(y,S);let w=t.render.frame;r[y.id]!==w&&(d(y),r[y.id]=w)}function u(y){let b=h();y.__bindingPointIndex=b;let v=i.createBuffer(),S=y.__size,w=y.usage;return i.bindBuffer(i.UNIFORM_BUFFER,v),i.bufferData(i.UNIFORM_BUFFER,S,w),i.bindBuffer(i.UNIFORM_BUFFER,null),i.bindBufferBase(i.UNIFORM_BUFFER,b,v),v}function h(){for(let y=0;y<a;y++)if(o.indexOf(y)===-1)return o.push(y),y;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function d(y){let b=s[y.id],v=y.uniforms,S=y.__cache;i.bindBuffer(i.UNIFORM_BUFFER,b);for(let w=0,C=v.length;w<C;w++){let I=Array.isArray(v[w])?v[w]:[v[w]];for(let M=0,_=I.length;M<_;M++){let E=I[M];if(p(E,w,M,S)===!0){let R=E.__offset,U=Array.isArray(E.value)?E.value:[E.value],F=0;for(let O=0;O<U.length;O++){let L=U[O],z=x(L);typeof L=="number"||typeof L=="boolean"?(E.__data[0]=L,i.bufferSubData(i.UNIFORM_BUFFER,R+F,E.__data)):L.isMatrix3?(E.__data[0]=L.elements[0],E.__data[1]=L.elements[1],E.__data[2]=L.elements[2],E.__data[3]=0,E.__data[4]=L.elements[3],E.__data[5]=L.elements[4],E.__data[6]=L.elements[5],E.__data[7]=0,E.__data[8]=L.elements[6],E.__data[9]=L.elements[7],E.__data[10]=L.elements[8],E.__data[11]=0):(L.toArray(E.__data,F),F+=z.storage/Float32Array.BYTES_PER_ELEMENT)}i.bufferSubData(i.UNIFORM_BUFFER,R,E.__data)}}}i.bindBuffer(i.UNIFORM_BUFFER,null)}function p(y,b,v,S){let w=y.value,C=b+"_"+v;if(S[C]===void 0)return typeof w=="number"||typeof w=="boolean"?S[C]=w:S[C]=w.clone(),!0;{let I=S[C];if(typeof w=="number"||typeof w=="boolean"){if(I!==w)return S[C]=w,!0}else if(I.equals(w)===!1)return I.copy(w),!0}return!1}function g(y){let b=y.uniforms,v=0,S=16;for(let C=0,I=b.length;C<I;C++){let M=Array.isArray(b[C])?b[C]:[b[C]];for(let _=0,E=M.length;_<E;_++){let R=M[_],U=Array.isArray(R.value)?R.value:[R.value];for(let F=0,O=U.length;F<O;F++){let L=U[F],z=x(L),N=v%S,Y=N%z.boundary,j=N+Y;v+=Y,j!==0&&S-j<z.storage&&(v+=S-j),R.__data=new Float32Array(z.storage/Float32Array.BYTES_PER_ELEMENT),R.__offset=v,v+=z.storage}}}let w=v%S;return w>0&&(v+=S-w),y.__size=v,y.__cache={},this}function x(y){let b={boundary:0,storage:0};return typeof y=="number"||typeof y=="boolean"?(b.boundary=4,b.storage=4):y.isVector2?(b.boundary=8,b.storage=8):y.isVector3||y.isColor?(b.boundary=16,b.storage=12):y.isVector4?(b.boundary=16,b.storage=16):y.isMatrix3?(b.boundary=48,b.storage=48):y.isMatrix4?(b.boundary=64,b.storage=64):y.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",y),b}function m(y){let b=y.target;b.removeEventListener("dispose",m);let v=o.indexOf(b.__bindingPointIndex);o.splice(v,1),i.deleteBuffer(s[b.id]),delete s[b.id],delete r[b.id]}function f(){for(let y in s)i.deleteBuffer(s[y]);o=[],s={},r={}}return{bind:c,update:l,dispose:f}}var da=class{constructor(t={}){let{canvas:e=Ch(),context:n=null,depth:s=!0,stencil:r=!1,alpha:o=!1,antialias:a=!1,premultipliedAlpha:c=!0,preserveDrawingBuffer:l=!1,powerPreference:u="default",failIfMajorPerformanceCaveat:h=!1,reversedDepthBuffer:d=!1}=t;this.isWebGLRenderer=!0;let p;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");p=n.getContextAttributes().alpha}else p=o;let g=new Uint32Array(4),x=new Int32Array(4),m=null,f=null,y=[],b=[];this.domElement=e,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=Xn,this.toneMappingExposure=1,this.transmissionResolutionScale=1;let v=this,S=!1;this._outputColorSpace=cn;let w=0,C=0,I=null,M=-1,_=null,E=new ue,R=new ue,U=null,F=new Yt(0),O=0,L=e.width,z=e.height,N=1,Y=null,j=null,Z=new ue(0,0,L,z),lt=new ue(0,0,L,z),At=!1,Ot=new Ci,St=!1,q=!1,$=new jt,at=new H,ht=new ue,dt={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0},Pt=!1;function te(){return I===null?N:1}let D=n;function Wt(A,k){return e.getContext(A,k)}try{let A={alpha:!0,depth:s,stencil:r,antialias:a,premultipliedAlpha:c,preserveDrawingBuffer:l,powerPreference:u,failIfMajorPerformanceCaveat:h};if("setAttribute"in e&&e.setAttribute("data-engine",`three.js r${"180"}`),e.addEventListener("webglcontextlost",ut,!1),e.addEventListener("webglcontextrestored",bt,!1),e.addEventListener("webglcontextcreationerror",it,!1),D===null){let k="webgl2";if(D=Wt(k,A),D===null)throw Wt(k)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(A){throw console.error("THREE.WebGLRenderer: "+A.message),A}let Ut,Ft,gt,ne,yt,Vt,ve,oe,P,T,G,K,et,J,Lt,ct,Ct,Rt,rt,vt,zt,It,mt,Xt;function B(){Ut=new km(D),Ut.init(),It=new xg(D,Ut),Ft=new Dm(D,Ut,t,It),gt=new mg(D,Ut),Ft.reversedDepthBuffer&&d&&gt.buffers.depth.setReversed(!0),ne=new Gm(D),yt=new ng,Vt=new gg(D,Ut,gt,yt,Ft,It,ne),ve=new Fm(v),oe=new zm(v),P=new Zd(D),mt=new Pm(D,P),T=new Vm(D,P,ne,mt),G=new Xm(D,T,P,ne),rt=new Wm(D,Ft,Vt),ct=new Um(yt),K=new eg(v,ve,oe,Ut,Ft,mt,ct),et=new Mg(v,yt),J=new sg,Lt=new hg(Ut),Rt=new Im(v,ve,oe,gt,G,p,c),Ct=new fg(v,G,Ft),Xt=new bg(D,ne,Ft,gt),vt=new Lm(D,Ut,ne),zt=new Hm(D,Ut,ne),ne.programs=K.programs,v.capabilities=Ft,v.extensions=Ut,v.properties=yt,v.renderLists=J,v.shadowMap=Ct,v.state=gt,v.info=ne}B();let ot=new Hc(v,D);this.xr=ot,this.getContext=function(){return D},this.getContextAttributes=function(){return D.getContextAttributes()},this.forceContextLoss=function(){let A=Ut.get("WEBGL_lose_context");A&&A.loseContext()},this.forceContextRestore=function(){let A=Ut.get("WEBGL_lose_context");A&&A.restoreContext()},this.getPixelRatio=function(){return N},this.setPixelRatio=function(A){A!==void 0&&(N=A,this.setSize(L,z,!1))},this.getSize=function(A){return A.set(L,z)},this.setSize=function(A,k,W=!0){if(ot.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}L=A,z=k,e.width=Math.floor(A*N),e.height=Math.floor(k*N),W===!0&&(e.style.width=A+"px",e.style.height=k+"px"),this.setViewport(0,0,A,k)},this.getDrawingBufferSize=function(A){return A.set(L*N,z*N).floor()},this.setDrawingBufferSize=function(A,k,W){L=A,z=k,N=W,e.width=Math.floor(A*W),e.height=Math.floor(k*W),this.setViewport(0,0,A,k)},this.getCurrentViewport=function(A){return A.copy(E)},this.getViewport=function(A){return A.copy(Z)},this.setViewport=function(A,k,W,X){A.isVector4?Z.set(A.x,A.y,A.z,A.w):Z.set(A,k,W,X),gt.viewport(E.copy(Z).multiplyScalar(N).round())},this.getScissor=function(A){return A.copy(lt)},this.setScissor=function(A,k,W,X){A.isVector4?lt.set(A.x,A.y,A.z,A.w):lt.set(A,k,W,X),gt.scissor(R.copy(lt).multiplyScalar(N).round())},this.getScissorTest=function(){return At},this.setScissorTest=function(A){gt.setScissorTest(At=A)},this.setOpaqueSort=function(A){Y=A},this.setTransparentSort=function(A){j=A},this.getClearColor=function(A){return A.copy(Rt.getClearColor())},this.setClearColor=function(){Rt.setClearColor(...arguments)},this.getClearAlpha=function(){return Rt.getClearAlpha()},this.setClearAlpha=function(){Rt.setClearAlpha(...arguments)},this.clear=function(A=!0,k=!0,W=!0){let X=0;if(A){let V=!1;if(I!==null){let st=I.texture.format;V=st===Do||st===Lo||st===Po}if(V){let st=I.texture.type,xt=st===In||st===hi||st===us||st===fs||st===Co||st===Ro,wt=Rt.getClearColor(),Mt=Rt.getClearAlpha(),Bt=wt.r,kt=wt.g,Dt=wt.b;xt?(g[0]=Bt,g[1]=kt,g[2]=Dt,g[3]=Mt,D.clearBufferuiv(D.COLOR,0,g)):(x[0]=Bt,x[1]=kt,x[2]=Dt,x[3]=Mt,D.clearBufferiv(D.COLOR,0,x))}else X|=D.COLOR_BUFFER_BIT}k&&(X|=D.DEPTH_BUFFER_BIT),W&&(X|=D.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),D.clear(X)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){e.removeEventListener("webglcontextlost",ut,!1),e.removeEventListener("webglcontextrestored",bt,!1),e.removeEventListener("webglcontextcreationerror",it,!1),Rt.dispose(),J.dispose(),Lt.dispose(),yt.dispose(),ve.dispose(),oe.dispose(),G.dispose(),mt.dispose(),Xt.dispose(),K.dispose(),ot.dispose(),ot.removeEventListener("sessionstart",Sn),ot.removeEventListener("sessionend",ul),xi.stop()};function ut(A){A.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),S=!0}function bt(){console.log("THREE.WebGLRenderer: Context Restored."),S=!1;let A=ne.autoReset,k=Ct.enabled,W=Ct.autoUpdate,X=Ct.needsUpdate,V=Ct.type;B(),ne.autoReset=A,Ct.enabled=k,Ct.autoUpdate=W,Ct.needsUpdate=X,Ct.type=V}function it(A){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",A.statusMessage)}function tt(A){let k=A.target;k.removeEventListener("dispose",tt),Et(k)}function Et(A){Ht(A),yt.remove(A)}function Ht(A){let k=yt.get(A).programs;k!==void 0&&(k.forEach(function(W){K.releaseProgram(W)}),A.isShaderMaterial&&K.releaseShaderCache(A))}this.renderBufferDirect=function(A,k,W,X,V,st){k===null&&(k=dt);let xt=V.isMesh&&V.matrixWorld.determinant()<0,wt=cd(A,k,W,X,V);gt.setMaterial(X,xt);let Mt=W.index,Bt=1;if(X.wireframe===!0){if(Mt=T.getWireframeAttribute(W),Mt===void 0)return;Bt=2}let kt=W.drawRange,Dt=W.attributes.position,Kt=kt.start*Bt,he=(kt.start+kt.count)*Bt;st!==null&&(Kt=Math.max(Kt,st.start*Bt),he=Math.min(he,(st.start+st.count)*Bt)),Mt!==null?(Kt=Math.max(Kt,0),he=Math.min(he,Mt.count)):Dt!=null&&(Kt=Math.max(Kt,0),he=Math.min(he,Dt.count));let Se=he-Kt;if(Se<0||Se===1/0)return;mt.setup(V,X,wt,W,Mt);let _e,me=vt;if(Mt!==null&&(_e=P.get(Mt),me=zt,me.setIndex(_e)),V.isMesh)X.wireframe===!0?(gt.setLineWidth(X.wireframeLinewidth*te()),me.setMode(D.LINES)):me.setMode(D.TRIANGLES);else if(V.isLine){let Nt=X.linewidth;Nt===void 0&&(Nt=1),gt.setLineWidth(Nt*te()),V.isLineSegments?me.setMode(D.LINES):V.isLineLoop?me.setMode(D.LINE_LOOP):me.setMode(D.LINE_STRIP)}else V.isPoints?me.setMode(D.POINTS):V.isSprite&&me.setMode(D.TRIANGLES);if(V.isBatchedMesh)if(V._multiDrawInstances!==null)os("THREE.WebGLRenderer: renderMultiDrawInstances has been deprecated and will be removed in r184. Append to renderMultiDraw arguments and use indirection."),me.renderMultiDrawInstances(V._multiDrawStarts,V._multiDrawCounts,V._multiDrawCount,V._multiDrawInstances);else if(Ut.get("WEBGL_multi_draw"))me.renderMultiDraw(V._multiDrawStarts,V._multiDrawCounts,V._multiDrawCount);else{let Nt=V._multiDrawStarts,Me=V._multiDrawCounts,ee=V._multiDrawCount,sn=Mt?P.get(Mt).bytesPerElement:1,Wi=yt.get(X).currentProgram.getUniforms();for(let rn=0;rn<ee;rn++)Wi.setValue(D,"_gl_DrawID",rn),me.render(Nt[rn]/sn,Me[rn])}else if(V.isInstancedMesh)me.renderInstances(Kt,Se,V.count);else if(W.isInstancedBufferGeometry){let Nt=W._maxInstanceCount!==void 0?W._maxInstanceCount:1/0,Me=Math.min(W.instanceCount,Nt);me.renderInstances(Kt,Se,Me)}else me.render(Kt,Se)};function xe(A,k,W){A.transparent===!0&&A.side===de&&A.forceSinglePass===!1?(A.side=Ke,A.needsUpdate=!0,_r(A,k,W),A.side=Vn,A.needsUpdate=!0,_r(A,k,W),A.side=de):_r(A,k,W)}this.compile=function(A,k,W=null){W===null&&(W=A),f=Lt.get(W),f.init(k),b.push(f),W.traverseVisible(function(V){V.isLight&&V.layers.test(k.layers)&&(f.pushLight(V),V.castShadow&&f.pushShadow(V))}),A!==W&&A.traverseVisible(function(V){V.isLight&&V.layers.test(k.layers)&&(f.pushLight(V),V.castShadow&&f.pushShadow(V))}),f.setupLights();let X=new Set;return A.traverse(function(V){if(!(V.isMesh||V.isPoints||V.isLine||V.isSprite))return;let st=V.material;if(st)if(Array.isArray(st))for(let xt=0;xt<st.length;xt++){let wt=st[xt];xe(wt,W,V),X.add(wt)}else xe(st,W,V),X.add(st)}),f=b.pop(),X},this.compileAsync=function(A,k,W=null){let X=this.compile(A,k,W);return new Promise(V=>{function st(){if(X.forEach(function(xt){yt.get(xt).currentProgram.isReady()&&X.delete(xt)}),X.size===0){V(A);return}setTimeout(st,10)}Ut.get("KHR_parallel_shader_compile")!==null?st():setTimeout(st,10)})};let re=null;function Dn(A){re&&re(A)}function Sn(){xi.stop()}function ul(){xi.start()}let xi=new nu;xi.setAnimationLoop(Dn),typeof self<"u"&&xi.setContext(self),this.setAnimationLoop=function(A){re=A,ot.setAnimationLoop(A),A===null?xi.stop():xi.start()},ot.addEventListener("sessionstart",Sn),ot.addEventListener("sessionend",ul),this.render=function(A,k){if(k!==void 0&&k.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(S===!0)return;if(A.matrixWorldAutoUpdate===!0&&A.updateMatrixWorld(),k.parent===null&&k.matrixWorldAutoUpdate===!0&&k.updateMatrixWorld(),ot.enabled===!0&&ot.isPresenting===!0&&(ot.cameraAutoUpdate===!0&&ot.updateCamera(k),k=ot.getCamera()),A.isScene===!0&&A.onBeforeRender(v,A,k,I),f=Lt.get(A,b.length),f.init(k),b.push(f),$.multiplyMatrices(k.projectionMatrix,k.matrixWorldInverse),Ot.setFromProjectionMatrix($,Mn,k.reversedDepth),q=this.localClippingEnabled,St=ct.init(this.clippingPlanes,q),m=J.get(A,y.length),m.init(),y.push(m),ot.enabled===!0&&ot.isPresenting===!0){let st=v.xr.getDepthSensingMesh();st!==null&&Aa(st,k,-1/0,v.sortObjects)}Aa(A,k,0,v.sortObjects),m.finish(),v.sortObjects===!0&&m.sort(Y,j),Pt=ot.enabled===!1||ot.isPresenting===!1||ot.hasDepthSensing()===!1,Pt&&Rt.addToRenderList(m,A),this.info.render.frame++,St===!0&&ct.beginShadows();let W=f.state.shadowsArray;Ct.render(W,A,k),St===!0&&ct.endShadows(),this.info.autoReset===!0&&this.info.reset();let X=m.opaque,V=m.transmissive;if(f.setupLights(),k.isArrayCamera){let st=k.cameras;if(V.length>0)for(let xt=0,wt=st.length;xt<wt;xt++){let Mt=st[xt];fl(X,V,A,Mt)}Pt&&Rt.render(A);for(let xt=0,wt=st.length;xt<wt;xt++){let Mt=st[xt];dl(m,A,Mt,Mt.viewport)}}else V.length>0&&fl(X,V,A,k),Pt&&Rt.render(A),dl(m,A,k);I!==null&&C===0&&(Vt.updateMultisampleRenderTarget(I),Vt.updateRenderTargetMipmap(I)),A.isScene===!0&&A.onAfterRender(v,A,k),mt.resetDefaultState(),M=-1,_=null,b.pop(),b.length>0?(f=b[b.length-1],St===!0&&ct.setGlobalState(v.clippingPlanes,f.state.camera)):f=null,y.pop(),y.length>0?m=y[y.length-1]:m=null};function Aa(A,k,W,X){if(A.visible===!1)return;if(A.layers.test(k.layers)){if(A.isGroup)W=A.renderOrder;else if(A.isLOD)A.autoUpdate===!0&&A.update(k);else if(A.isLight)f.pushLight(A),A.castShadow&&f.pushShadow(A);else if(A.isSprite){if(!A.frustumCulled||Ot.intersectsSprite(A)){X&&ht.setFromMatrixPosition(A.matrixWorld).applyMatrix4($);let xt=G.update(A),wt=A.material;wt.visible&&m.push(A,xt,wt,W,ht.z,null)}}else if((A.isMesh||A.isLine||A.isPoints)&&(!A.frustumCulled||Ot.intersectsObject(A))){let xt=G.update(A),wt=A.material;if(X&&(A.boundingSphere!==void 0?(A.boundingSphere===null&&A.computeBoundingSphere(),ht.copy(A.boundingSphere.center)):(xt.boundingSphere===null&&xt.computeBoundingSphere(),ht.copy(xt.boundingSphere.center)),ht.applyMatrix4(A.matrixWorld).applyMatrix4($)),Array.isArray(wt)){let Mt=xt.groups;for(let Bt=0,kt=Mt.length;Bt<kt;Bt++){let Dt=Mt[Bt],Kt=wt[Dt.materialIndex];Kt&&Kt.visible&&m.push(A,xt,Kt,W,ht.z,Dt)}}else wt.visible&&m.push(A,xt,wt,W,ht.z,null)}}let st=A.children;for(let xt=0,wt=st.length;xt<wt;xt++)Aa(st[xt],k,W,X)}function dl(A,k,W,X){let V=A.opaque,st=A.transmissive,xt=A.transparent;f.setupLightsView(W),St===!0&&ct.setGlobalState(v.clippingPlanes,W),X&&gt.viewport(E.copy(X)),V.length>0&&vr(V,k,W),st.length>0&&vr(st,k,W),xt.length>0&&vr(xt,k,W),gt.buffers.depth.setTest(!0),gt.buffers.depth.setMask(!0),gt.buffers.color.setMask(!0),gt.setPolygonOffset(!1)}function fl(A,k,W,X){if((W.isScene===!0?W.overrideMaterial:null)!==null)return;f.state.transmissionRenderTarget[X.id]===void 0&&(f.state.transmissionRenderTarget[X.id]=new En(1,1,{generateMipmaps:!0,type:Ut.has("EXT_color_buffer_half_float")||Ut.has("EXT_color_buffer_float")?ds:In,minFilter:li,samples:4,stencilBuffer:r,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:Qt.workingColorSpace}));let st=f.state.transmissionRenderTarget[X.id],xt=X.viewport||E;st.setSize(xt.z*v.transmissionResolutionScale,xt.w*v.transmissionResolutionScale);let wt=v.getRenderTarget(),Mt=v.getActiveCubeFace(),Bt=v.getActiveMipmapLevel();v.setRenderTarget(st),v.getClearColor(F),O=v.getClearAlpha(),O<1&&v.setClearColor(16777215,.5),v.clear(),Pt&&Rt.render(W);let kt=v.toneMapping;v.toneMapping=Xn;let Dt=X.viewport;if(X.viewport!==void 0&&(X.viewport=void 0),f.setupLightsView(X),St===!0&&ct.setGlobalState(v.clippingPlanes,X),vr(A,W,X),Vt.updateMultisampleRenderTarget(st),Vt.updateRenderTargetMipmap(st),Ut.has("WEBGL_multisampled_render_to_texture")===!1){let Kt=!1;for(let he=0,Se=k.length;he<Se;he++){let _e=k[he],me=_e.object,Nt=_e.geometry,Me=_e.material,ee=_e.group;if(Me.side===de&&me.layers.test(X.layers)){let sn=Me.side;Me.side=Ke,Me.needsUpdate=!0,pl(me,W,X,Nt,Me,ee),Me.side=sn,Me.needsUpdate=!0,Kt=!0}}Kt===!0&&(Vt.updateMultisampleRenderTarget(st),Vt.updateRenderTargetMipmap(st))}v.setRenderTarget(wt,Mt,Bt),v.setClearColor(F,O),Dt!==void 0&&(X.viewport=Dt),v.toneMapping=kt}function vr(A,k,W){let X=k.isScene===!0?k.overrideMaterial:null;for(let V=0,st=A.length;V<st;V++){let xt=A[V],wt=xt.object,Mt=xt.geometry,Bt=xt.group,kt=xt.material;kt.allowOverride===!0&&X!==null&&(kt=X),wt.layers.test(W.layers)&&pl(wt,k,W,Mt,kt,Bt)}}function pl(A,k,W,X,V,st){A.onBeforeRender(v,k,W,X,V,st),A.modelViewMatrix.multiplyMatrices(W.matrixWorldInverse,A.matrixWorld),A.normalMatrix.getNormalMatrix(A.modelViewMatrix),V.onBeforeRender(v,k,W,X,A,st),V.transparent===!0&&V.side===de&&V.forceSinglePass===!1?(V.side=Ke,V.needsUpdate=!0,v.renderBufferDirect(W,k,X,V,A,st),V.side=Vn,V.needsUpdate=!0,v.renderBufferDirect(W,k,X,V,A,st),V.side=de):v.renderBufferDirect(W,k,X,V,A,st),A.onAfterRender(v,k,W,X,V,st)}function _r(A,k,W){k.isScene!==!0&&(k=dt);let X=yt.get(A),V=f.state.lights,st=f.state.shadowsArray,xt=V.state.version,wt=K.getParameters(A,V.state,st,k,W),Mt=K.getProgramCacheKey(wt),Bt=X.programs;X.environment=A.isMeshStandardMaterial?k.environment:null,X.fog=k.fog,X.envMap=(A.isMeshStandardMaterial?oe:ve).get(A.envMap||X.environment),X.envMapRotation=X.environment!==null&&A.envMap===null?k.environmentRotation:A.envMapRotation,Bt===void 0&&(A.addEventListener("dispose",tt),Bt=new Map,X.programs=Bt);let kt=Bt.get(Mt);if(kt!==void 0){if(X.currentProgram===kt&&X.lightsStateVersion===xt)return gl(A,wt),kt}else wt.uniforms=K.getUniforms(A),A.onBeforeCompile(wt,v),kt=K.acquireProgram(wt,Mt),Bt.set(Mt,kt),X.uniforms=wt.uniforms;let Dt=X.uniforms;return(!A.isShaderMaterial&&!A.isRawShaderMaterial||A.clipping===!0)&&(Dt.clippingPlanes=ct.uniform),gl(A,wt),X.needsLights=hd(A),X.lightsStateVersion=xt,X.needsLights&&(Dt.ambientLightColor.value=V.state.ambient,Dt.lightProbe.value=V.state.probe,Dt.directionalLights.value=V.state.directional,Dt.directionalLightShadows.value=V.state.directionalShadow,Dt.spotLights.value=V.state.spot,Dt.spotLightShadows.value=V.state.spotShadow,Dt.rectAreaLights.value=V.state.rectArea,Dt.ltc_1.value=V.state.rectAreaLTC1,Dt.ltc_2.value=V.state.rectAreaLTC2,Dt.pointLights.value=V.state.point,Dt.pointLightShadows.value=V.state.pointShadow,Dt.hemisphereLights.value=V.state.hemi,Dt.directionalShadowMap.value=V.state.directionalShadowMap,Dt.directionalShadowMatrix.value=V.state.directionalShadowMatrix,Dt.spotShadowMap.value=V.state.spotShadowMap,Dt.spotLightMatrix.value=V.state.spotLightMatrix,Dt.spotLightMap.value=V.state.spotLightMap,Dt.pointShadowMap.value=V.state.pointShadowMap,Dt.pointShadowMatrix.value=V.state.pointShadowMatrix),X.currentProgram=kt,X.uniformsList=null,kt}function ml(A){if(A.uniformsList===null){let k=A.currentProgram.getUniforms();A.uniformsList=xs.seqWithValue(k.seq,A.uniforms)}return A.uniformsList}function gl(A,k){let W=yt.get(A);W.outputColorSpace=k.outputColorSpace,W.batching=k.batching,W.batchingColor=k.batchingColor,W.instancing=k.instancing,W.instancingColor=k.instancingColor,W.instancingMorph=k.instancingMorph,W.skinning=k.skinning,W.morphTargets=k.morphTargets,W.morphNormals=k.morphNormals,W.morphColors=k.morphColors,W.morphTargetsCount=k.morphTargetsCount,W.numClippingPlanes=k.numClippingPlanes,W.numIntersection=k.numClipIntersection,W.vertexAlphas=k.vertexAlphas,W.vertexTangents=k.vertexTangents,W.toneMapping=k.toneMapping}function cd(A,k,W,X,V){k.isScene!==!0&&(k=dt),Vt.resetTextureUnits();let st=k.fog,xt=X.isMeshStandardMaterial?k.environment:null,wt=I===null?v.outputColorSpace:I.isXRRenderTarget===!0?I.texture.colorSpace:Ei,Mt=(X.isMeshStandardMaterial?oe:ve).get(X.envMap||xt),Bt=X.vertexColors===!0&&!!W.attributes.color&&W.attributes.color.itemSize===4,kt=!!W.attributes.tangent&&(!!X.normalMap||X.anisotropy>0),Dt=!!W.morphAttributes.position,Kt=!!W.morphAttributes.normal,he=!!W.morphAttributes.color,Se=Xn;X.toneMapped&&(I===null||I.isXRRenderTarget===!0)&&(Se=v.toneMapping);let _e=W.morphAttributes.position||W.morphAttributes.normal||W.morphAttributes.color,me=_e!==void 0?_e.length:0,Nt=yt.get(X),Me=f.state.lights;if(St===!0&&(q===!0||A!==_)){let Ye=A===_&&X.id===M;ct.setState(X,A,Ye)}let ee=!1;X.version===Nt.__version?(Nt.needsLights&&Nt.lightsStateVersion!==Me.state.version||Nt.outputColorSpace!==wt||V.isBatchedMesh&&Nt.batching===!1||!V.isBatchedMesh&&Nt.batching===!0||V.isBatchedMesh&&Nt.batchingColor===!0&&V.colorTexture===null||V.isBatchedMesh&&Nt.batchingColor===!1&&V.colorTexture!==null||V.isInstancedMesh&&Nt.instancing===!1||!V.isInstancedMesh&&Nt.instancing===!0||V.isSkinnedMesh&&Nt.skinning===!1||!V.isSkinnedMesh&&Nt.skinning===!0||V.isInstancedMesh&&Nt.instancingColor===!0&&V.instanceColor===null||V.isInstancedMesh&&Nt.instancingColor===!1&&V.instanceColor!==null||V.isInstancedMesh&&Nt.instancingMorph===!0&&V.morphTexture===null||V.isInstancedMesh&&Nt.instancingMorph===!1&&V.morphTexture!==null||Nt.envMap!==Mt||X.fog===!0&&Nt.fog!==st||Nt.numClippingPlanes!==void 0&&(Nt.numClippingPlanes!==ct.numPlanes||Nt.numIntersection!==ct.numIntersection)||Nt.vertexAlphas!==Bt||Nt.vertexTangents!==kt||Nt.morphTargets!==Dt||Nt.morphNormals!==Kt||Nt.morphColors!==he||Nt.toneMapping!==Se||Nt.morphTargetsCount!==me)&&(ee=!0):(ee=!0,Nt.__version=X.version);let sn=Nt.currentProgram;ee===!0&&(sn=_r(X,k,V));let Wi=!1,rn=!1,ws=!1,be=sn.getUniforms(),pn=Nt.uniforms;if(gt.useProgram(sn.program)&&(Wi=!0,rn=!0,ws=!0),X.id!==M&&(M=X.id,rn=!0),Wi||_!==A){gt.buffers.depth.getReversed()&&A.reversedDepth!==!0&&(A._reversedDepth=!0,A.updateProjectionMatrix()),be.setValue(D,"projectionMatrix",A.projectionMatrix),be.setValue(D,"viewMatrix",A.matrixWorldInverse);let je=be.map.cameraPosition;je!==void 0&&je.setValue(D,at.setFromMatrixPosition(A.matrixWorld)),Ft.logarithmicDepthBuffer&&be.setValue(D,"logDepthBufFC",2/(Math.log(A.far+1)/Math.LN2)),(X.isMeshPhongMaterial||X.isMeshToonMaterial||X.isMeshLambertMaterial||X.isMeshBasicMaterial||X.isMeshStandardMaterial||X.isShaderMaterial)&&be.setValue(D,"isOrthographic",A.isOrthographicCamera===!0),_!==A&&(_=A,rn=!0,ws=!0)}if(V.isSkinnedMesh){be.setOptional(D,V,"bindMatrix"),be.setOptional(D,V,"bindMatrixInverse");let Ye=V.skeleton;Ye&&(Ye.boneTexture===null&&Ye.computeBoneTexture(),be.setValue(D,"boneTexture",Ye.boneTexture,Vt))}V.isBatchedMesh&&(be.setOptional(D,V,"batchingTexture"),be.setValue(D,"batchingTexture",V._matricesTexture,Vt),be.setOptional(D,V,"batchingIdTexture"),be.setValue(D,"batchingIdTexture",V._indirectTexture,Vt),be.setOptional(D,V,"batchingColorTexture"),V._colorsTexture!==null&&be.setValue(D,"batchingColorTexture",V._colorsTexture,Vt));let mn=W.morphAttributes;if((mn.position!==void 0||mn.normal!==void 0||mn.color!==void 0)&&rt.update(V,W,sn),(rn||Nt.receiveShadow!==V.receiveShadow)&&(Nt.receiveShadow=V.receiveShadow,be.setValue(D,"receiveShadow",V.receiveShadow)),X.isMeshGouraudMaterial&&X.envMap!==null&&(pn.envMap.value=Mt,pn.flipEnvMap.value=Mt.isCubeTexture&&Mt.isRenderTargetTexture===!1?-1:1),X.isMeshStandardMaterial&&X.envMap===null&&k.environment!==null&&(pn.envMapIntensity.value=k.environmentIntensity),rn&&(be.setValue(D,"toneMappingExposure",v.toneMappingExposure),Nt.needsLights&&ld(pn,ws),st&&X.fog===!0&&et.refreshFogUniforms(pn,st),et.refreshMaterialUniforms(pn,X,N,z,f.state.transmissionRenderTarget[A.id]),xs.upload(D,ml(Nt),pn,Vt)),X.isShaderMaterial&&X.uniformsNeedUpdate===!0&&(xs.upload(D,ml(Nt),pn,Vt),X.uniformsNeedUpdate=!1),X.isSpriteMaterial&&be.setValue(D,"center",V.center),be.setValue(D,"modelViewMatrix",V.modelViewMatrix),be.setValue(D,"normalMatrix",V.normalMatrix),be.setValue(D,"modelMatrix",V.matrixWorld),X.isShaderMaterial||X.isRawShaderMaterial){let Ye=X.uniformsGroups;for(let je=0,Ca=Ye.length;je<Ca;je++){let vi=Ye[je];Xt.update(vi,sn),Xt.bind(vi,sn)}}return sn}function ld(A,k){A.ambientLightColor.needsUpdate=k,A.lightProbe.needsUpdate=k,A.directionalLights.needsUpdate=k,A.directionalLightShadows.needsUpdate=k,A.pointLights.needsUpdate=k,A.pointLightShadows.needsUpdate=k,A.spotLights.needsUpdate=k,A.spotLightShadows.needsUpdate=k,A.rectAreaLights.needsUpdate=k,A.hemisphereLights.needsUpdate=k}function hd(A){return A.isMeshLambertMaterial||A.isMeshToonMaterial||A.isMeshPhongMaterial||A.isMeshStandardMaterial||A.isShadowMaterial||A.isShaderMaterial&&A.lights===!0}this.getActiveCubeFace=function(){return w},this.getActiveMipmapLevel=function(){return C},this.getRenderTarget=function(){return I},this.setRenderTargetTextures=function(A,k,W){let X=yt.get(A);X.__autoAllocateDepthBuffer=A.resolveDepthBuffer===!1,X.__autoAllocateDepthBuffer===!1&&(X.__useRenderToTexture=!1),yt.get(A.texture).__webglTexture=k,yt.get(A.depthTexture).__webglTexture=X.__autoAllocateDepthBuffer?void 0:W,X.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(A,k){let W=yt.get(A);W.__webglFramebuffer=k,W.__useDefaultFramebuffer=k===void 0};let ud=D.createFramebuffer();this.setRenderTarget=function(A,k=0,W=0){I=A,w=k,C=W;let X=!0,V=null,st=!1,xt=!1;if(A){let Mt=yt.get(A);if(Mt.__useDefaultFramebuffer!==void 0)gt.bindFramebuffer(D.FRAMEBUFFER,null),X=!1;else if(Mt.__webglFramebuffer===void 0)Vt.setupRenderTarget(A);else if(Mt.__hasExternalTextures)Vt.rebindTextures(A,yt.get(A.texture).__webglTexture,yt.get(A.depthTexture).__webglTexture);else if(A.depthBuffer){let Dt=A.depthTexture;if(Mt.__boundDepthTexture!==Dt){if(Dt!==null&&yt.has(Dt)&&(A.width!==Dt.image.width||A.height!==Dt.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");Vt.setupDepthRenderbuffer(A)}}let Bt=A.texture;(Bt.isData3DTexture||Bt.isDataArrayTexture||Bt.isCompressedArrayTexture)&&(xt=!0);let kt=yt.get(A).__webglFramebuffer;A.isWebGLCubeRenderTarget?(Array.isArray(kt[k])?V=kt[k][W]:V=kt[k],st=!0):A.samples>0&&Vt.useMultisampledRTT(A)===!1?V=yt.get(A).__webglMultisampledFramebuffer:Array.isArray(kt)?V=kt[W]:V=kt,E.copy(A.viewport),R.copy(A.scissor),U=A.scissorTest}else E.copy(Z).multiplyScalar(N).floor(),R.copy(lt).multiplyScalar(N).floor(),U=At;if(W!==0&&(V=ud),gt.bindFramebuffer(D.FRAMEBUFFER,V)&&X&&gt.drawBuffers(A,V),gt.viewport(E),gt.scissor(R),gt.setScissorTest(U),st){let Mt=yt.get(A.texture);D.framebufferTexture2D(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_CUBE_MAP_POSITIVE_X+k,Mt.__webglTexture,W)}else if(xt){let Mt=k;for(let Bt=0;Bt<A.textures.length;Bt++){let kt=yt.get(A.textures[Bt]);D.framebufferTextureLayer(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0+Bt,kt.__webglTexture,W,Mt)}}else if(A!==null&&W!==0){let Mt=yt.get(A.texture);D.framebufferTexture2D(D.FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,Mt.__webglTexture,W)}M=-1},this.readRenderTargetPixels=function(A,k,W,X,V,st,xt,wt=0){if(!(A&&A.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Mt=yt.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&xt!==void 0&&(Mt=Mt[xt]),Mt){gt.bindFramebuffer(D.FRAMEBUFFER,Mt);try{let Bt=A.textures[wt],kt=Bt.format,Dt=Bt.type;if(!Ft.textureFormatReadable(kt)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!Ft.textureTypeReadable(Dt)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}k>=0&&k<=A.width-X&&W>=0&&W<=A.height-V&&(A.textures.length>1&&D.readBuffer(D.COLOR_ATTACHMENT0+wt),D.readPixels(k,W,X,V,It.convert(kt),It.convert(Dt),st))}finally{let Bt=I!==null?yt.get(I).__webglFramebuffer:null;gt.bindFramebuffer(D.FRAMEBUFFER,Bt)}}},this.readRenderTargetPixelsAsync=async function(A,k,W,X,V,st,xt,wt=0){if(!(A&&A.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Mt=yt.get(A).__webglFramebuffer;if(A.isWebGLCubeRenderTarget&&xt!==void 0&&(Mt=Mt[xt]),Mt)if(k>=0&&k<=A.width-X&&W>=0&&W<=A.height-V){gt.bindFramebuffer(D.FRAMEBUFFER,Mt);let Bt=A.textures[wt],kt=Bt.format,Dt=Bt.type;if(!Ft.textureFormatReadable(kt))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!Ft.textureTypeReadable(Dt))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");let Kt=D.createBuffer();D.bindBuffer(D.PIXEL_PACK_BUFFER,Kt),D.bufferData(D.PIXEL_PACK_BUFFER,st.byteLength,D.STREAM_READ),A.textures.length>1&&D.readBuffer(D.COLOR_ATTACHMENT0+wt),D.readPixels(k,W,X,V,It.convert(kt),It.convert(Dt),0);let he=I!==null?yt.get(I).__webglFramebuffer:null;gt.bindFramebuffer(D.FRAMEBUFFER,he);let Se=D.fenceSync(D.SYNC_GPU_COMMANDS_COMPLETE,0);return D.flush(),await Rh(D,Se,4),D.bindBuffer(D.PIXEL_PACK_BUFFER,Kt),D.getBufferSubData(D.PIXEL_PACK_BUFFER,0,st),D.deleteBuffer(Kt),D.deleteSync(Se),st}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(A,k=null,W=0){let X=Math.pow(2,-W),V=Math.floor(A.image.width*X),st=Math.floor(A.image.height*X),xt=k!==null?k.x:0,wt=k!==null?k.y:0;Vt.setTexture2D(A,0),D.copyTexSubImage2D(D.TEXTURE_2D,W,0,0,xt,wt,V,st),gt.unbindTexture()};let dd=D.createFramebuffer(),fd=D.createFramebuffer();this.copyTextureToTexture=function(A,k,W=null,X=null,V=0,st=null){st===null&&(V!==0?(os("WebGLRenderer: copyTextureToTexture function signature has changed to support src and dst mipmap levels."),st=V,V=0):st=0);let xt,wt,Mt,Bt,kt,Dt,Kt,he,Se,_e=A.isCompressedTexture?A.mipmaps[st]:A.image;if(W!==null)xt=W.max.x-W.min.x,wt=W.max.y-W.min.y,Mt=W.isBox3?W.max.z-W.min.z:1,Bt=W.min.x,kt=W.min.y,Dt=W.isBox3?W.min.z:0;else{let mn=Math.pow(2,-V);xt=Math.floor(_e.width*mn),wt=Math.floor(_e.height*mn),A.isDataArrayTexture?Mt=_e.depth:A.isData3DTexture?Mt=Math.floor(_e.depth*mn):Mt=1,Bt=0,kt=0,Dt=0}X!==null?(Kt=X.x,he=X.y,Se=X.z):(Kt=0,he=0,Se=0);let me=It.convert(k.format),Nt=It.convert(k.type),Me;k.isData3DTexture?(Vt.setTexture3D(k,0),Me=D.TEXTURE_3D):k.isDataArrayTexture||k.isCompressedArrayTexture?(Vt.setTexture2DArray(k,0),Me=D.TEXTURE_2D_ARRAY):(Vt.setTexture2D(k,0),Me=D.TEXTURE_2D),D.pixelStorei(D.UNPACK_FLIP_Y_WEBGL,k.flipY),D.pixelStorei(D.UNPACK_PREMULTIPLY_ALPHA_WEBGL,k.premultiplyAlpha),D.pixelStorei(D.UNPACK_ALIGNMENT,k.unpackAlignment);let ee=D.getParameter(D.UNPACK_ROW_LENGTH),sn=D.getParameter(D.UNPACK_IMAGE_HEIGHT),Wi=D.getParameter(D.UNPACK_SKIP_PIXELS),rn=D.getParameter(D.UNPACK_SKIP_ROWS),ws=D.getParameter(D.UNPACK_SKIP_IMAGES);D.pixelStorei(D.UNPACK_ROW_LENGTH,_e.width),D.pixelStorei(D.UNPACK_IMAGE_HEIGHT,_e.height),D.pixelStorei(D.UNPACK_SKIP_PIXELS,Bt),D.pixelStorei(D.UNPACK_SKIP_ROWS,kt),D.pixelStorei(D.UNPACK_SKIP_IMAGES,Dt);let be=A.isDataArrayTexture||A.isData3DTexture,pn=k.isDataArrayTexture||k.isData3DTexture;if(A.isDepthTexture){let mn=yt.get(A),Ye=yt.get(k),je=yt.get(mn.__renderTarget),Ca=yt.get(Ye.__renderTarget);gt.bindFramebuffer(D.READ_FRAMEBUFFER,je.__webglFramebuffer),gt.bindFramebuffer(D.DRAW_FRAMEBUFFER,Ca.__webglFramebuffer);for(let vi=0;vi<Mt;vi++)be&&(D.framebufferTextureLayer(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,yt.get(A).__webglTexture,V,Dt+vi),D.framebufferTextureLayer(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,yt.get(k).__webglTexture,st,Se+vi)),D.blitFramebuffer(Bt,kt,xt,wt,Kt,he,xt,wt,D.DEPTH_BUFFER_BIT,D.NEAREST);gt.bindFramebuffer(D.READ_FRAMEBUFFER,null),gt.bindFramebuffer(D.DRAW_FRAMEBUFFER,null)}else if(V!==0||A.isRenderTargetTexture||yt.has(A)){let mn=yt.get(A),Ye=yt.get(k);gt.bindFramebuffer(D.READ_FRAMEBUFFER,dd),gt.bindFramebuffer(D.DRAW_FRAMEBUFFER,fd);for(let je=0;je<Mt;je++)be?D.framebufferTextureLayer(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,mn.__webglTexture,V,Dt+je):D.framebufferTexture2D(D.READ_FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,mn.__webglTexture,V),pn?D.framebufferTextureLayer(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,Ye.__webglTexture,st,Se+je):D.framebufferTexture2D(D.DRAW_FRAMEBUFFER,D.COLOR_ATTACHMENT0,D.TEXTURE_2D,Ye.__webglTexture,st),V!==0?D.blitFramebuffer(Bt,kt,xt,wt,Kt,he,xt,wt,D.COLOR_BUFFER_BIT,D.NEAREST):pn?D.copyTexSubImage3D(Me,st,Kt,he,Se+je,Bt,kt,xt,wt):D.copyTexSubImage2D(Me,st,Kt,he,Bt,kt,xt,wt);gt.bindFramebuffer(D.READ_FRAMEBUFFER,null),gt.bindFramebuffer(D.DRAW_FRAMEBUFFER,null)}else pn?A.isDataTexture||A.isData3DTexture?D.texSubImage3D(Me,st,Kt,he,Se,xt,wt,Mt,me,Nt,_e.data):k.isCompressedArrayTexture?D.compressedTexSubImage3D(Me,st,Kt,he,Se,xt,wt,Mt,me,_e.data):D.texSubImage3D(Me,st,Kt,he,Se,xt,wt,Mt,me,Nt,_e):A.isDataTexture?D.texSubImage2D(D.TEXTURE_2D,st,Kt,he,xt,wt,me,Nt,_e.data):A.isCompressedTexture?D.compressedTexSubImage2D(D.TEXTURE_2D,st,Kt,he,_e.width,_e.height,me,_e.data):D.texSubImage2D(D.TEXTURE_2D,st,Kt,he,xt,wt,me,Nt,_e);D.pixelStorei(D.UNPACK_ROW_LENGTH,ee),D.pixelStorei(D.UNPACK_IMAGE_HEIGHT,sn),D.pixelStorei(D.UNPACK_SKIP_PIXELS,Wi),D.pixelStorei(D.UNPACK_SKIP_ROWS,rn),D.pixelStorei(D.UNPACK_SKIP_IMAGES,ws),st===0&&k.generateMipmaps&&D.generateMipmap(Me),gt.unbindTexture()},this.initRenderTarget=function(A){yt.get(A).__webglFramebuffer===void 0&&Vt.setupRenderTarget(A)},this.initTexture=function(A){A.isCubeTexture?Vt.setTextureCube(A,0):A.isData3DTexture?Vt.setTexture3D(A,0):A.isDataArrayTexture||A.isCompressedArrayTexture?Vt.setTexture2DArray(A,0):Vt.setTexture2D(A,0),gt.unbindTexture()},this.resetState=function(){w=0,C=0,I=null,gt.reset(),mt.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return Mn}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(t){this._outputColorSpace=t;let e=this.getContext();e.drawingBufferColorSpace=Qt._getDrawingBufferColorSpace(t),e.unpackColorSpace=Qt._getUnpackColorSpace()}};var ft=(i,t,e)=>new H(i,t,e),ie=Math.PI*2;function We(i){let t=i>>>0;return()=>(t=Math.imul(t,1664525)+1013904223>>>0,t/4294967296)}function Bi(i,t,e){let n=i.length-1,s=wn(Math.floor(t),0,n-1),r=wn(t-s),o=a=>{if(!a||a===n)return 0;if(a===1&&e!==void 0)return e;let c=i[a]-i[a-1],l=i[a+1]-i[a];return c*l<=0?0:2*c*l/(c+l)};return Tt(i[s],i[s+1],r*r*(3-2*r))+r*(1-r)*(o(s)*(1-r)-o(s+1)*r)}var zi=(i,t)=>{let e=new zn;return e.name=t,i.add(e),e},au=i=>[(i>>16)/255,(i>>8&255)/255,(i&255)/255],Ae=(i,t)=>(Array.isArray(i)?i:au(i)).map(e=>t*e),Ee=class{positions=[];colors=[];tri(t,e,n,s,r=s,o=s){this.positions.push(...t,...e,...n);for(let a of[s,r,o])this.colors.push(...Array.isArray(a)?a:au(a));return this}quad(t,e,n,s,r,o=r){return this.tri(t,e,n,r).tri(t,n,s,o)}join(t,e,n,s=!1){for(let r=0;r<t.length;r++){let o=(r+1)%t.length,a=typeof n=="function"?n(r,0):n,c=typeof n=="function"?n(r,1):n;s?this.quad(t[o],e[o],e[r],t[r],c,a):this.quad(t[r],t[o],e[o],e[r],a,c)}return this}rod(t,e,n,s,r,o=8){let a=ft(...e).sub(ft(...t)).normalize(),c=a.clone().cross(Math.abs(a.y)>.94?ft(1,0,0):ft(0,1,0)).normalize(),l=a.clone().cross(c),u=(p,g)=>Array.from({length:o},(x,m)=>{let f=ie*m/o;return ft(...p).addScaledVector(c,g*Math.cos(f)).addScaledVector(l,g*Math.sin(f)).toArray()}),h=u(t,n),d=u(e,s);for(let p=0;p<o;p++){let g=(p+1)%o;n&&this.tri(t,h[g],h[p],r),s&&this.tri(e,d[p],d[g],r)}return this.join(h,d,r)}ellipsoid(t,e,n,s=9,r=5){let o;for(let a=0;a<=r;a++){let c=Math.PI*a/r,l=Array.from({length:s},(u,h)=>{let d=ie*(h+.22*(a%2))/s;return[t[0]+e[0]*Math.cos(d)*Math.sin(c),t[1]+e[1]*Math.cos(c),t[2]+e[2]*Math.sin(d)*Math.sin(c)]});o&&this.join(o,l,n,a%2),o=l}return this}geometry(){let t=new He;return t.setAttribute("position",new ce(this.positions,3)),t.setAttribute("pigment",new ce(this.colors,3)),t.computeVertexNormals(),t}mesh(t,e,n){let s=new Te(this.geometry(),e);return s.name=n,t.add(s),s}};var Sg=[.99,.42,-8.1,-29,-51,-73,-95,-117];function cu(i,t=1/0,e=0,n=0){let s=i<=1.06?1:0,r=wn((1.78-i)/.68),o=wn(i/(16/9),.66,1.17),a=wn(i/.462,.825,1.48),c=(l,u)=>Tt(l,u,s);return{portrait:s,aspect:i,height:t/i,bottomInset:n,inset:e,headroom:s*wn((e+58)*i/t-.105,0,Math.min(.061,e*i/t)),entryClearance:7.58+2.35*(1-nt(307,366,t)),lastShift:s?0:.062*(1-nt(695,1100,t)),lurePass:s*(1-nt(332,447,t)),lureHold:s*wn((790-t/i+e*3.47)/255,0,1.15),commandClearance:s*(1-nt(665,941,t/i)),x:[1+Math.max(0,i-1.78)*10.25,-.6,-11.87,-12.1,-10.3,-11.2,-13.1,-11.8].map((l,u)=>c(l,[.4,-3.2,-2.296,-10,-9.5,-9.7,-10.9,-10.1][u])),y:Sg.map((l,u)=>c(l,[1.82,.42,-25.7,-44.3,-63.9,-84.7,-105,-125.6][u])),z:[13.42,32,27,28,27,26.8,27.5,27.8],sx:[.724,.762,.62,.685,.69,.69,.69,.68].map((l,u)=>c(l+r*(u<2?.028:.012),[.55,.59,.5,.5,.5,.5,.5,.5][u])),sy:[.95643,.498,.678,.5,.5,.5,.5,.5].map((l,u)=>c(l,[1.009,.604,.56,.591,.606,.583,.594,.6][u])),gate:[1,1,1,1,1,1,1,1].map((l,u)=>c(.675*(1+r*(u===0?.12:.19)),[.951,1.278,1.01,.94,.94,.94,.94,.94][u]/Math.min(1,a))),width:o,tall:a}}var wg=[[3,0,0],[3.57,2.4,0],[4,0,-16.5],[4.18,-5.181,-31.6],[4.353,-9.41,0],[5,0,0]],Tg=[[3,0,0],[3.542,-1.89,0],[4,0,5.91],[4.272,2.27,10.48],[4.44,3.53,0],[5,0,0]],Eg=[[1,.42,-6.14],[1.221,-1.078,-9.34],[1.5,-8.948,-37.72],[2,-25.7,-2*26.12*18.6/(26.12+18.6)]];function Wc(i,t){if(t<=i[0][0])return i[0][1];if(t>=i.at(-1)[0])return i.at(-1)[1];let e=1;for(;i[e][0]<t;)e++;let[n,s,r]=i[e-1],[o,a,c]=i[e],l=(t-n)/(o-n);return Tt(s,a,l*l*(3-2*l))+(o-n)*l*(1-l)*(r*(1-l)-c*l)}function lu(i,t,e,n,s=1,r){let{aspect:o,x:a,y:c,z:l,sx:u,sy:h,gate:d}=t,p=s*nt(.9,2.4,e),g=e<1?(1-t.portrait)*Math.sin(Math.PI*(1-(1-e)**2.08))**2:0,x=(2.84*t.portrait+.778*(1-nt(1.21,1.58,o)))*nt(1.065,1.52,e)*(1-nt(1.582,2.026,e)),m=t.portrait*d[6]*Math.min(.586,o)*9.16*nt(5.155,5.612,e)*(1-nt(5.749+.063*t.lurePass,6.042+.013*t.lurePass,e)),f=e-4,y=e-(.527+.052*t.portrait)*f*Math.max(0,1-f*f)**3,b=nt(3.96,4.285+.052*t.portrait,e)*(1-nt(4.403,4.86,e)),v=t.portrait*Math.min(.78,o)*d[4]*t.entryClearance*nt(3.206,3.489,e)*(1-nt(3.64,4.078,e)),S=Wc(Tg,e)*d[4]*Math.min(1.91,o)*.837,w=Bi(a,y)+g*Tt(1.46,-.91,nt(.137,.343,e))-x-m+S-v,C=Bi(l,e)+Wc(wg,e),I=3.48*g,M=(t.portrait&&e>1&&e<2?Wc(Eg,e):Bi(c,y,Tt(-2.66,-6.14,t.portrait)))+I;i.position.set(w+.065*p*Math.sin(.31*n),M+.054*p*Math.sin(.42*n),C+.025*p*Math.sin(.36*n));let _=Bi(d,e),E=Bi(u,e)+(e<2?(w+x)/(C*_*o)*(1-nt(1,2,e)):0);E-=b*.035;let R=Bi(h,e)-I*.743/(C*_)+b*(.212-.047*t.portrait);if(R+=t.headroom*.94*nt(.28,.785,e)*(1-nt(1.038,1.66,e)),R+=t.lureHold*.09*nt(5.918,6.142,e)*(1-nt(6.155,6.672,e)),r){let[F,O,L]=r;E=.5+(E-F)/L,R=.5+(R-O)/L,_*=L}i.aspect=o,i.fov=360/Math.PI*Math.atan(.5*_),i.updateProjectionMatrix();let U=i.projectionMatrix;return U.elements[8]=1-2*E,U.elements[9]=2*R-1,i.projectionMatrixInverse.copy(U).invert(),i.updateMatrixWorld(),{offsetX:E,offsetY:R,aperture:_}}function Re(i,t,e,n,s,r=n,o=s){let a=i.gate[t]*(i.z[t]-e),c=a*i.aspect;return{x:i.x[t]+(Tt(n,r,i.portrait)+(t===7?i.lastShift:0)-i.sx[t])*c,y:i.y[t]+(i.sy[t]-Tt(s,o,i.portrait))*a,z:e,width:c,height:a}}function hu(){return{bellLight:{value:new ue(0,0,0,1)},lureLight:{value:new ue(0,0,0,1)},deepLight:{value:new ue(0,0,0,1)},flooded:{value:1},emission:{value:new H}}}function Ag(i){return .836+.183*Math.sin(.298*i+.834*Math.sin(.113*i+.47))+.128*Math.sin(.419*i+1.891+.57*Math.sin(.09*i+1.7))+.093*Math.sin(.784*i-.348+.35*Math.cos(.237*i))+.064*Math.sin(.157*i+1.12)}function uu(i){let t,e;return{reframe(n){let s=Re(n,7,-6.8,.715,1.485,.692,1.464);i.deepLight.value.set(s.x,s.y,s.z,.539*s.height),t=-n.y[6]+.395*(n.y[6]-n.y[7]),e=-n.y[7]-.91},update(n,s){i.flooded.value=nt(t,t+8.41,-n),i.emission.value.set(0,0,Ag(s)*nt(t,e,-n))}}}var _s=`
uniform vec4 bellLight, lureLight, deepLight;
uniform vec3 emission;

float localPower(vec3 p,vec4 lamp){
  vec3 r=(lamp.xyz-p)/lamp.w;
  float d2=dot(r,r);
  return exp(-.114*d2)/(1.+.66*d2);
}
vec3 lightOnSpeck(vec3 p){
  return vec3(.104,1.48,1.36)*localPower(p,bellLight)*emission.x+
         vec3(.036,.727,1.)*localPower(p,lureLight)*emission.y;
}

// Analytic scattering along the view ray through a Gaussian volume,
// evaluated at closest approach. The floor is a very broad, low emitter.
float mist(vec3 ray,vec4 lamp,vec3 shape){
  vec3 q=(lamp.xyz-cameraPosition)*shape/lamp.w;
  vec3 d=normalize(ray*shape);
  float t=max(0.,dot(q,d));
  q-=d*t;
  return exp(-dot(q,q));
}
vec3 scatteredLight(vec2 uv){
  vec3 ray=vec3((uv-offset)*vec2(aspect,-1.)*aperture,-1.);
  vec3 color=vec3(0.);
  if(emission.x>0.){
    float cell=mist(ray,bellLight,vec3(.512,.559,.522));
    color+=vec3(.002,.085,.109)*cell*emission.x;
  }
  if(emission.y>0.){
    float cell=mist(ray,lureLight,vec3(.847));
    color+=vec3(.003,.054,.096)*cell*emission.y;
  }
  if(emission.z>0.){
    float cell=mist(ray,deepLight,vec3(.58,1.,1.));
    color+=mix(vec3(.109,.006,.003),vec3(.164,.052,.006),cell)*cell*emission.z;
  }
  return color;
}
`;var du=[3,5,7,9,11],pa=1+2*du.length;function fu(){return{disc:{value:Array.from({length:pa},()=>new ue)},penumbra:{value:0}}}function pu(i,t,e){let n=new H,s=new H,r=[];for(let{section:o}of e)for(let a of du)r.push(o[a]);return function(a){if(!i.disc)return;let c=t.scale.x,l=t.position.y-a;if(i.penumbra.value=t.visible?nt(-15,-6,l)*(1-nt(12,21,l)):0,!i.penumbra.value)return;let u=i.disc.value;u[0].copy(t.position).w=.344*c;for(let h=0;h<r.length;h++){let{points:d}=r[h];n.fromArray(d[0]).applyMatrix4(t.matrixWorld),s.fromArray(d[4]).applyMatrix4(t.matrixWorld);let p=.395*n.distanceTo(s)+.042*c;u[h+1].copy(n.lerp(s,.448)).w=p}}}var mu=`
uniform vec4 disc[${pa}];
uniform float penumbra;

// The refracted sun has finite angular extent. Blur the occluder as
// the receiver recedes downstream. The same geometry dims marine snow.
float directShadow(vec3 p){
  if(penumbra<=0.)return 0.;
  float mass=0.;
  for(int i=0;i<${pa};i++){
    vec3 q=disc[i].xyz-p;
    float h=dot(q,transmitted);
    vec3 d=q-h*transmitted;
    float r=disc[i].w;
    float area=r*r+.017*h*h;
    float occlusion=exp(-1.28*dot(d,d)/area)*r*r/area;
    mass+=occlusion*smoothstep(0.,r,h);
  }
  return (1.-exp(-1.34*mass))*penumbra;
}

// Integrate the soft shadow, including the volume between scattering
// sheets. Find the closest points between each shaft of darkness and
// the line of sight. Reject light behind the viewer or above the fin.
float shadowThroughWater(vec2 uv){
  if(penumbra<=0.)return 0.;
  vec3 ray=normalize(vec3((uv-offset)*vec2(aspect,-1.)*aperture,-1.));
  float c=dot(ray,transmitted);
  float k=1./max(.02,1.-c*c);
  vec3 side=cross(transmitted,ray);
  float volume=0.;
  for(int i=0;i<${pa};i++){
    vec3 delta=disc[i].xyz-cameraPosition;
    float d=dot(delta,side);
    float s=dot(delta,transmitted);
    float range=(dot(delta,ray)-s*c)*k;
    float h=s-c*range;
    float r=disc[i].w;
    float area=r*r+.021*h*h;
    float thickness=r*r*inversesqrt(area);
    float cut=smoothstep(.0,3.,range)*smoothstep(-.15*r,.83*r,h);
    cut*=1.-smoothstep(5.,21.,h);
    volume+=exp(-1.19*k*d*d/area)*thickness*cut;
  }
  return (1.-exp(-.395*volume*sqrt(k)))*penumbra;
}
`;var gu=[[.295,-.216,.223,.037,.81,.94],[-.46,-.28,.319,.022,2.4,.96],[1.46,1.6,1.08,.034,0,.211],[.7,-3.1,.82,.028,Math.PI/2,.148],[.65,.63,-.95,.057,0,.418],[1.03,4.3,-.78,.021,Math.PI/2,.077]],Cg=[[4.28,5.55,1.41,.00375,0,.12],[-2.87,8.813,-1.633,.00283,Math.PI*.5,.087],[-7.13,3.98,.652,.00312,1.16,.11],[11.796,.56,.446,.00153,.32,.074],[-10.572,5.776,-.892,.00104,.97,.135],[14.883,-4.523,.567,86e-5,3.6,.091]],xu=gu.map(([i,t,e,n,s])=>`${n}*sin(dot(p.xz,vec2(${i},${t}))+(${e})*t+${s.toFixed(7)})`).join(`+
              `),rr=.752,Ms=.793,ar=-.246,Xc=-Math.sqrt(1-Ms*Ms-ar*ar);function vu(i,t){let e=1/Math.sqrt(1+i*i+t*t),n=(Ms*i+ar*t-Xc)*e,s=(rr*n-Math.sqrt(1-rr*rr*(1-n*n)))*e;return(rr*Ms-s*i)/(rr*Xc+s)}var or=vu(0,0),qc=-102,_u=128,Oe=1280,di=32,ui=di+1,Yc=96,yu=or*ar/Ms,ys=[16.15,4.81,-11.08],ma=Oe/_u,Rg=Oe*4;function Mu(){let i=new Float32Array(Oe*ui),t=new Uint8Array(Rg*ui),e=new hs(t,Oe,ui);e.minFilter=e.magFilter=Ze,e.name="Irradianza dalla superficie";let n=Oe*ys.length,s=gu.concat(Cg).map(([f,y,b,v,S,w])=>{let C=new Float32Array(n),I=new Float32Array(n);for(let M=0;M<n;M++){let _=qc+(M%Oe+.5)/ma,E=ys[Math.floor(M/Oe)],R=f*_+y*E+S;C[M]=Math.cos(R)*v,I[M]=Math.sin(R)*v}return{a:C,b:I,kx:f,kz:y,rate:b,weight:w,k2:f*f+y*y}}),r=new Float32Array(n),o=new Float32Array(n),a=new Float32Array(n),c=new Float32Array(n),l=new Int32Array(ui),u=new Int32Array(ui),h=Yc/di,d=6;function p(f,y){let b=ui,v=0,S=Oe,w=0;for(let C=0;C<ui;C++){let I=d,M=Oe-d;if(f){let _=f.projectionMatrix.elements,E=f.position,R=h*C,U=C===di||y===ys.length-1?f.far:Math.max(0,E.z-ys[y+1]+yu*(R+h)),F=-E.y+Math.max(0,(1-_[9])*U/_[5]),O=-E.y-Math.max(0,(1+_[9])*U/_[5]);if(C>0&&F<R-h-1||C<di&&O>R+h+1){u[C]=l[C]=0;continue}let L=h*Math.abs(or)+1,z=E.x+R*or-qc;I=Math.max(I,Math.floor((z-L-Math.max(0,(1-_[8])*U/_[0]))*ma)),M=Math.min(M,Math.ceil((z+L+Math.max(0,(1+_[8])*U/_[0]))*ma))}l[C]=I,u[C]=M,!(I>=M)&&(b=Math.min(b,C),v=C+1,S=Math.min(S,I-d-2),w=Math.max(w,M+d+2))}return{begin:b,end:v,left:S,right:w}}let g=NaN,x=!1;function m(f,y){if(!(g===f&&x)){x=g===f||!y,g=f,t.fill(0),r.fill(0),o.fill(0),a.fill(1),c.fill(0);for(let{a:b,b:v,kx:S,kz:w,rate:C,weight:I,k2:M}of s){let _=Math.cos(f*C),E=Math.sin(f*C),R=M*Math.sqrt(I)*(M>18?.675:1);for(let U=0;U<n;U++){let F=b[U]*E+v[U]*_,O=M>2?1+.59*c[U]:1,L=(b[U]*_-v[U]*E)*I*O;r[U]+=S*L,o[U]+=w*L,M<2&&(c[U]+=F*7.2),a[U]+=F*(R*1.56+I*4.77)*O}}for(let b=0;b<ys.length;b++){let{begin:v,end:S,left:w,right:C}=p(x?null:y,b);if(v!==S){i.fill(0);for(let I=0;I<Oe;I++){let M=I+Oe*b,_=(or-vu(r[M],o[M]))*h*ma;if(I+Math.max(0,_*di)<w||I+Math.min(0,_*di)>C)continue;let E=Math.max(.08,a[M]),R=I;for(let U=0;U<v;U++)R+=_;for(let U=v*Oe;U<S*Oe;U+=Oe,R+=_){let F=Math.floor(R);if(F<0||F>=Oe-1)continue;let O=U+F,L=R-F;i[O]+=E*(1-L),i[O+1]+=E*L}}for(let I=v;I<S;I++){let M=.52*I/di,_=I*Oe+u[I];for(let E=I*Oe+l[I];E<_;E++){let R=i[E-1]+i[E+1],U=i[E-2]+i[E+2],F=i[E-3]+i[E+3],O=.262*i[E]+.206*R+.115*U+.048*F,L=.128*i[E]+.124*R+.108*U+.087*F+.065*(i[E-4]+i[E+4])+.041*(i[E-5]+i[E+5])+.011*(i[E-6]+i[E+6]),z=O+(L-O)*M,N=Math.max(0,z-.644);t[E*4+b]=255*N/(1.475+N)}}}}e.needsUpdate=!0}}return{map:e,update:m}}var cr=`
const vec3 incident=vec3(${(-Ms).toFixed(7)},${(-Xc).toFixed(7)},${(-ar).toFixed(7)});
const float bearing=${or.toFixed(8)};
const float pitchZ=${yu.toFixed(8)};
const vec3 transmitted=normalize(vec3(bearing,1.,pitchZ));
`,ga=`
${cr}
${mu}
uniform sampler2D irradiance;
const vec3 layers=vec3(${ys.map(i=>i.toFixed(2)).join(",")});

// A taller gate reveals more ocean. Its first submerged shot is deeper
// in the set. Scale the water clarity, retaining the same light direction.
float waterDepth(float d){
  d=max(0.,d);
  float nearD=.338*d, farD=1.09*d-19.68;
  float blend=max(0.,3.8-abs(nearD-farD));
  return mix(d,max(nearD,farD)+blend*blend/15.2,portrait);
}
float daylight(float d){
  return 1.-smoothstep(48.,77.,d);
}
vec3 causticField(vec2 p){
  float d=clamp(-p.y,0.,${Yc}.);
  vec2 uv=vec2((p.x+d*bearing-(${qc}.))/${_u}.,
               (d*${di}./${Yc}.+.5)/${ui}.);
  float shore=smoothstep(.002,.047,uv.x)*(1.-smoothstep(.936,.992,uv.x));
  return texture2D(irradiance,uv).rgb*shore;
}
float fluxAt(vec3 p){
  vec3 b=causticField(p.xy);
  float z=p.z-pitchZ*p.y;
  float lower=mix(b.b,b.g,smoothstep(layers.z,layers.y,z));
  return mix(lower,b.r,smoothstep(layers.y,layers.x,z));
}

float inBeam(vec3 p){
  return fluxAt(p)*(1.-directShadow(p));
}

float shaftsAt(vec2 uv) {
  vec2 dir=(uv-offset)*vec2(aspect,-1.)*aperture;
  // Intersect the actual perspective ray with each refracted sheet.
  vec3 range=(cameraPosition.z-layers-pitchZ*cameraPosition.y)/(1.+pitchZ*dir.y);
  vec2 eye=cameraPosition.xy;
  vec2 a=eye+dir*range.x, b=eye+dir*range.y, c=eye+dir*range.z;
  float nearBeam=causticField(a).r*smoothstep(-1.,3.,-a.y);
  float midBeam=causticField(b).g*smoothstep(-1.,5.,-b.y);
  float farBeam=causticField(c).b*smoothstep(-1.,7.,-c.y);
  // Finite pockets of scatterers suspended in the three water masses.
  // The flow is slow compared with the frequencies of the waves.
  vec3 scatter=.642+.272*sin(vec3(.29,-.21,.34)*vec3(a.x,b.x,c.x)
                           +vec3(.37,.45,-.23)*vec3(a.y,b.y,c.y)
                           +seconds*vec3(-.052,.09,.078));
  scatter+=.18*sin(vec3(a.x,b.x,c.y)*.65+seconds*.126+scatter*4.);
  vec3 motes=sin(vec3(.194,.11,-.177)*vec3(a.x,b.y,c.x)
    +vec3(.041,.15,.22)*vec3(a.y,b.x,c.y)+seconds*vec3(.032,-.059,.063));
  scatter*=.979+.31*motes;
  // A finite path must separate the observer from the scattering water.
  // This matters when swimming up to and beneath the first bundle.
  vec3 fog=smoothstep(vec3(.3),vec3(9.),range);
  return dot(vec3(nearBeam,midBeam,farBeam),fog*scatter*vec3(.35,.578,.33));
}
`;function bu(){return{...hu(),...fu(),irradiance:{value:null},seconds:{value:0},aperture:{value:.675},aspect:{value:1},portrait:{value:0},offset:{value:new $t},pixels:{value:new $t},sun:{value:new $t},surface:{value:0},detail:{value:1},editorial:{value:1}}}var Yn=`
uniform float seconds, aperture, aspect, portrait, surface, detail;
uniform vec2 offset, pixels, sun;
float square(float x){return x*x;}
float hash(float n){return fract(sin(n*782.381)*1864.537);}
float noise(float v){
  float n=floor(v);
  return mix(hash(n),hash(n+1.),smoothstep(0.,1.,fract(v)));
}
float dither(){
  return (fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.;
}
vec3 fogColor(float d){
  vec3 c=mix(vec3(.002,.57,.79),vec3(.008,.23,.55),smoothstep(8.,29.,d));
  c=mix(c,vec3(.012,.08,.314),smoothstep(24.,51.,d));
  c=mix(c,vec3(.005,.035,.114),smoothstep(45.,74.,d));
  c=mix(c,vec3(.002,.012,.038),smoothstep(70.,115.,d));
  return c;
}
vec3 skyColor(vec2 uv){
  float h=clamp(uv.y/max(surface,.4),0.,1.);
  vec3 sky=mix(vec3(.0,.441,.942),vec3(.029,.698,1.),h);
  // The strongest return on the horizon is in the direction of the
  // snow and mist. Keep open sky bluer on the seaward side of the frame.
  float bank=mix(smoothstep(.04,.65,uv.x),1.,portrait);
  sky+=mix(vec3(.263,.126,.001),vec3(.54,.237,.001),bank)*pow(h,2.48);
  float horizon=1.-smoothstep(.525,.98,surface);
  sky+=vec3(.0,.004,.085)*horizon*pow(1.-h,2.);
  sky*=1.-.025*smoothstep(.43,1.,h);
  return mix(sky,vec3(.05,.81,.92),smoothstep(.0,4.5,-cameraPosition.y));
}
vec2 screenUV(){return vec2(0.,1.)+gl_FragCoord.xy/pixels*vec2(1.,-1.);}
`,Ln=`
${Yn}

${ga}
${_s}

vec3 column(vec2 uv){
  float depth=waterDepth(-cameraPosition.y);
  float sound=smoothstep(15.,29.,depth)*(1.-smoothstep(30.,46.,depth));
  float water=max(0.,uv.y-surface+max(0.,depth-2.)*.096);
  float deep=smoothstep(.15,8.35,depth);
  float distanceToLight = mix(water,uv.y,deep);
  float fromTop = max(0.,1.-distanceToLight);
  float bay=smoothstep(.04,.69,uv.x);
  // Work in units of frame height so a portrait crop never straightens
  // the light. The refracted source often lies outside the portrait gate.
  float zenith=mix(.419,.539,portrait);
  float skyward=(uv.x-mix(.706+.035*smoothstep(9.,29.,depth),.568,portrait))*aspect+bearing*(uv.y-zenith);
  float shelfAxis=(uv.x-sun.x+.258)*aspect+bearing*water;
  float x=mix(shelfAxis/(1.53-.711*portrait),skyward/(1.43-.412*portrait),deep);
  float pool=exp(-square(x*3.7)-square(distanceToLight*1.27));
  float cone=exp(-square(x*5.6)-distanceToLight*1.98);
  vec3 c=mix(vec3(.003,.088,.335),vec3(.0,.51,.685),exp(-water*4.86));
  c+=mix(vec3(.0,.49,.46),vec3(.0,.2,.24),bay)*pool*.48;
  float shallowsBeam=exp(-square(((uv.x-.448)*aspect+bearing*water)*(3.45+1.67*portrait))-water*6.4);
  c+=vec3(.01,.41,.39)*shallowsBeam;
  c+=vec3(.01,.145,.16)*exp(-water*23.);
  // Blue ambient return and transmitted light either side
  // of the shelf, strongest immediately under the turquoise meniscus.
  float shaft=exp(-square(((uv.x-.401)*aspect+bearing*water)*(3.76+1.89*portrait))-water*3.59);
  c+=vec3(.002,.125,.155)+vec3(.0,.285,.157)*shaft;
  c-=vec3(.001,.036,.083)*smoothstep(.18,.56,water);
  vec3 shallows=mix(vec3(.002,.32,.704),vec3(.00,.659,.873),pow(fromTop,.72));
  shallows+=vec3(.0,.15,.1)*pool;
  c=mix(c,shallows,deep);
  // Light scattered from the open water softens the first pool under
  // the shelf. It reaches the lens even from the unlit side of the ice.
  float shelf=deep*(1.-smoothstep(10.,23.,depth));
  float d=depth+(uv.y-.44)*(12.-10.7*sound)*smoothstep(6.,22.,depth);
  vec3 waterColor=mix(vec3(.016,.197,.54),vec3(.013,.146,.449),uv.y);
  waterColor+=vec3(.0,.112,.156)*pool*(1.-.53*sound);
  // Diffuse return at the silver shoal carries green and blue farther
  // out of the shafts than at the mouth of the glacial shelf.
  waterColor+=vec3(.0,.049,.043)*sound*smoothstep(.03,.78,uv.y);
  c=mix(c,waterColor,smoothstep(7.,30.,d));
  vec3 cobalt=vec3(.004,.069,.317)+vec3(0.,.141,.193)*pool;
  cobalt+=vec3(.002,.032,.069)*cone;
  c=mix(c,cobalt,smoothstep(27.,52.,d));
  vec3 twilight=vec3(.005,.029,.083)+vec3(0.,.017,.026)*pool;
  c=mix(c,twilight,smoothstep(48.,74.,d));
  // Below the last scatterers the background contains no directional
  // sunlight. Only local sources can light this part of the column.
  vec3 night=mix(vec3(.002,.011,.036),vec3(.002,.005,.015),uv.y);
  c=mix(c,night,smoothstep(69.,91.,d));
  c=mix(c,vec3(.001,.003,.009),smoothstep(97.,119.,d));
  float rays=0.;
  float day=daylight(depth);
  if(day>0.){
    float sun=daylight(d)*day;
    float center=mix(.371,.526,portrait);
    float falloff=square((uv.y-center)*mix(2.77,3.54,portrait));
    float focus=exp(-square(skyward*3.58)-falloff);
    float diffuse=exp(-square(skyward*2.48)-falloff*.68);
    // The densest illuminated pocket lies out in the water column.
    // Rays reach the milky, open side of the shelf after a short path.
    float clear=mix(smoothstep(.347,.572,uv.x),smoothstep(.267,.436,uv.y),portrait);
    float visibility=sun*(.25+.75*smoothstep(1.,8.,depth))*(.127+.873*clear);
    float shade=shadowThroughWater(uv);
    float field=shaftsAt(uv)*(1.-.577*shade);
    c*=1.-.158*shade*sun*(.23+.77*diffuse);
    // A second pocket of glacial flour along the broken shelf catches
    // refracted sunlight. The clear gap beyond remains a deep blue.
    float fall=(uv.x-.372)*aspect+bearing*(water-.014);
    float undercut=exp(-square(fall*5.36)-water*4.76);
    float mask=(1.-deep)*(1.-portrait*.75)*smoothstep(.263,.387,uv.x);
    float headlight=exp(-square(fall*2.85)-water*4.62);
    float rim=exp(-square(fall*5.7)-water*3.1);
    c+=mask*(vec3(.0,.198,.16)*headlight+
      vec3(.0,.85,.857)*max(0.,field-.121)*(1.27*undercut+1.51*rim));
    // The larger vertical field samples a longer stretch of the
    // milky shallows. A little more of its radiance is diffuse.
    float soft=portrait*(1.-smoothstep(14.,42.,d));
    rays=max(0.,field-.069)*visibility*(1.-.296*soft);
    c+=vec3(.00,.058,.048)*pool*deep*sun;
    c+=vec3(.019,.243,.332)*rays*(.912*focus+.42*diffuse)*(1.-.28*sound*smoothstep(.36,.6,uv.y))*(1.22-.4*smoothstep(14.,42.,d));
    // The strongest return is just above the swimmers. On tall gates
    // this patch stays clear of the reading area.
    float lit=exp(-square(skyward*4.85)-square((uv.y-center+.091)*5.78));
    float exposure=clear*lit*deep*sun*(1.-(.4-.224*sound)*portrait);
    c+=exposure*(.47+field*1.19)*vec3(.009,.126,.118)*(.714+.227*sound);
    float inlet=exp(-square((skyward+.105)*4.36)-square((uv.y-.413)*3.94));
    c+=vec3(.004,.848,.822)*rays*inlet*deep*(1.-smoothstep(12.,32.,d));
  }
  // Backlighting at the waterline falls away quickly once the lens
  // looks up at the ceiling. Scattering picks out the gaps in the lip.
  float edge=shelf*(1.-portrait)*(1.-smoothstep(.0,.365,uv.y));
  c-=vec3(.0,.142,.118)*edge;
  c+=vec3(.07,.17,.19)*exp(-water*130.)*(.46+.54*bay);
  vec3 shelfColor=mix(vec3(.002,.58,.805),vec3(.002,.431,.748),uv.y);
  shelfColor+=vec3(.0,.128,.062)*exp(-square(skyward*3.23)-uv.y*1.72);
  shelfColor+=vec3(.0,.101,.093)*rays*pool;
  c=mix(c,shelfColor,.39*shelf);
  float stream=shelf*(1.-portrait)*exp(-square((skyward+.178)*4.3)-square((uv.y-.347)*5.45));
  c+=vec3(.022,1.16,.906)*(rays-.093)*stream;
  return c+scatteredLight(uv);
}`,Ig=`
${Ln}
varying vec2 coord;
void main() {
  vec2 uv=coord;
  float spread=.001+smoothstep(.0,4.,-cameraPosition.y)*.105;
  float below=smoothstep(surface-spread,surface+spread,uv.y);
  below=mix(below,1.,smoothstep(3.,7.,-cameraPosition.y));
  vec3 c=vec3(0.);
  if(below<1.){
    c=skyColor(uv);
  }
  if(below>0.) c=mix(c,column(uv),below);
  gl_FragColor=vec4(c+dither(),1.);
}`;function Su(i,t){let e=Mu();t.irradiance.value=e.map;let n=new Te(new Gn(2,2),new Jt({uniforms:t,vertexShader:`varying vec2 coord;
    void main(){coord=vec2(uv.x,1.-uv.y);gl_Position=vec4(position.xy,1.,1.);}`,fragmentShader:Ig,depthTest:!1,depthWrite:!1}));return n.frustumCulled=!1,n.name="Volume di luce",n.renderOrder=-200,i.add(n),(s,r,o,a)=>{(o>.141||t.surface.value<1.035)&&s>-97&&e.update(r,a)}}var Zc=`
attribute vec3 pigment;
varying vec3 albedo, world, normalW;
void main(){
  albedo=pigment;
  mat4 basis=modelMatrix;
  #ifdef USE_INSTANCING
    basis*=instanceMatrix;
  #endif
  world=(basis*vec4(position,1.)).xyz;
  normalW=normalize(mat3(basis)*normal);
  gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;function wu(i){return new Jt({uniforms:i,vertexShader:Zc,fragmentShader:`
    ${Ln}
    varying vec3 albedo, world, normalW;
    void main(){
      // The ceiling of the ocean now hides the entire snow cap. Avoid
      // ghosting through the attenuated edges of the refraction pass.
      if(cameraPosition.y < -2.54 && world.y > .001) discard;
      vec3 eye=cameraPosition-world;
      vec3 view=normalize(eye);
      vec3 n=normalW;
      vec3 sunDirection=normalize(mix(incident,transmitted,.66));
      float fresnel=pow(1.-abs(dot(view,n)),3.);
      float ndl=dot(n,sunDirection);
      float depth=max(0.,-world.y);
      vec3 snow=albedo*(.961+ndl*.052);
      snow+=vec3(.034,.049,.048)*(fresnel+.84*pow(max(0.,dot(n,normalize(sunDirection+view))),8.));
      snow+=vec3(.0,.01,.042)*(1.-smoothstep(.0,.25,albedo.r));
      snow+=vec3(.019,.026,.046)*(world.y*.125);
      snow*=.964+.048*smoothstep(0.,6.,world.y)+.018*cos(.94*world.x+world.z);
      snow-=vec3(.019,.028,.004)*smoothstep(.42,.91,albedo.r)*(1.-smoothstep(.91,1.,albedo.r));
      snow=mix(snow,vec3(.0,.714,.87),smoothstep(.1,2.6,-cameraPosition.y));
      ndl=dot(n,transmitted);
      vec3 ice=albedo*(.894+.128*ndl);
      // The luminous fracture plane gets a narrow band of transmitted
      // white light. Scatter more blue into the cooler, unlit buttresses.
      float polished=smoothstep(.72,.93,albedo.r);
      float cap=smoothstep(.07,.77,depth)*(1.-smoothstep(2.4,4.2,depth));
      float blue=smoothstep(2.85,5.73,depth)*(1.-smoothstep(7.,11.,depth));
      // Longer path through blue ice below the first shelf. Green light is
      // absorbed more quickly. Pale fracture lines transmit light from above.
      ice*=exp(-depth*vec3(.147,.104,.038));
      float sunward=1.-smoothstep(-10.,5.8,world.x);
      float plunge=smoothstep(0.,7.8,-cameraPosition.y);
      ice+=vec3(.0,.037,.086)*sunward;
      ice+=vec3(.0,.068,.106)*fresnel;
      ice.b+=.094*smoothstep(-4.,2.,world.x);
      ice+=vec3(.0,.098,.192)*smoothstep(.47,3.8,depth)*(1.-smoothstep(6.7,12.,depth))*(1.-plunge);
      ice.g+=.083*(1.-smoothstep(3.,7.,depth))*max(0.,albedo.g-.4);
      ice.g-=.068*cap*(1.-polished);
      float transmission=pow(max(0.,albedo.g),4.);
      ice+=vec3(.039,.032,.05)*transmission;
      ice+=vec3(.077,.067,.069)*transmission*plunge;
      ice+=vec3(.0,.17,.1)*plunge*sunward+vec3(.0,.096,.061)*sunward*albedo.g;
      ice+=vec3(.0,.19,.18)*plunge*albedo.g*smoothstep(7.,15.,depth);
      float faces=clamp(.24+.87*albedo.g+.52*ndl+.24*fresnel,0.,1.);
      ice+=vec3(.025,.356,.33)*faces*smoothstep(8.,18.,depth)*plunge;
      ice.b-=.122*(1.-plunge)*smoothstep(.2,2.1,depth);
      ice.g+=.072*(1.-plunge)*(1.-smoothstep(1.7,3.8,depth))*sunward;
      ice+=vec3(.022,.058,.094)*(1.-plunge)*sunward*smoothstep(4.,8.,depth);
      vec2 caustic=(world.xz-world.y*vec2(bearing,pitchZ))*.78;
      float l=sin(caustic.x*3.+seconds*.49+cos(caustic.y*1.68+seconds*.45))+
              cos(caustic.y*2.+seconds*.67+sin(caustic.x*1.7-seconds*.27));
      float pulse=inBeam(world);
      ice+=vec3(.24,.57,.53)*(.078*exp(-abs(l)*6.8)+.036*(l+1.)+.138*pulse*clamp(.65+.57*ndl,.05,1.)) *exp(-depth*.18);
      float travel=length(eye);
      float fog=1.-exp(-.027*max(0.,travel-17.)*(.17+.83*plunge));
      ice=mix(ice,fogColor(depth),fog);
      ice+=vec3(.0,.12,.17)*exp(-abs(world.y)*4.);
      // A film of glacial flour reflects diffuse cyan light under the
      // surface. As the view turns upwards, the snow colours fall away.
      vec3 film=mix(vec3(.001,.396,.689),vec3(.0,.66,.85),sunward);
      float scatter=.76*(1.-smoothstep(0.,2.97,depth))+.104;
      ice=mix(ice*mix(vec3(1.),vec3(.956,.837,.948),plunge),film,scatter*plunge);
      ice+=vec3(.003,.086,.164)*faces*smoothstep(3.,7.,depth)*(1.-plunge);
      ice+=vec3(0.,-.006,.039)*blue*(1.-plunge);
      float vein=smoothstep(.22,.74,albedo.g);
      ice+=vec3(0.,.16,.116)*blue*vein*(1.-plunge);
      ice-=vec3(.071,.064,.03)*(1.-polished)*cap*(1.-plunge)*pow(albedo.g,2.);
      ice-=vec3(.0,.015,.022)*smoothstep(4.,8.,depth)*(1.-plunge);
      ice+=vec3(.092,.124,.117)*smoothstep(.65,.94,albedo.g)*cap*sunward;
      ice+=vec3(.042,.136,.11)*vein*smoothstep(2.,5.,depth)*plunge*sunward;
      // Light carried through fine seracs. The denser stone-blue
      // shoulder drops into shadow on the reverse side of the ridge.
      float window=smoothstep(.71,.96,albedo.g)*smoothstep(2.35,3.54,depth);
      float rimLight=.068+.132*window;
      float shade=(.764+.203*vein)*(.984+.154*ndl);
      ice=mix(ice,ice*shade*vec3(.96,.96,1.04)+vec3(.16,.32,.88)*rimLight,plunge);
      ice+=vec3(.0,.051,.092)*smoothstep(.41,.78,albedo.g)*smoothstep(4.2,6.,depth)*(1.-plunge);
      ice+=vec3(.59,.077,.068)*polished*cap*(1.-plunge);
      ice-=vec3(.05,.156,.059)*cap*(1.-polished)*(1.-plunge)*smoothstep(-6.,-2.,world.x);
      ice+=vec3(.0,.112,.094)*cap*(1.-plunge)*smoothstep(-2.,1.,world.x);
      ice-=vec3(.0,.082,.022)*smoothstep(5.,7.,depth)*(1.-plunge);
      ice-=vec3(.039,.137,.071)*smoothstep(7.7,8.9,world.z)*smoothstep(4.12,5.47,depth)*(1.-plunge);
      // In thin blue ice, short paths through fresh breaks expose a
      // white core. In the water below, these faces read from the side.
      float rime=smoothstep(.71,.994,albedo.g)*cap;
      float slant=smoothstep(.037,.496,albedo.r);
      ice+=vec3(.139,.054,.064)*slant*rime*(.253+.747*plunge);
      ice+=vec3(.23,.144,.082)*(1.-smoothstep(-10.55,-8.5,world.x))*rime;
      ice+=vec3(.0,.062,.015)*cap*smoothstep(.5,.91,albedo.g)*
           (1.-smoothstep(.0,2.77,world.x))*(1.-plunge);
      vec3 c=mix(snow,ice,1.-smoothstep(-.044,.045,world.y));
      // A plume of suspended ice crystals on the western shelf. Its
      // edges disappear first when looking up through the shallows.
      if(cameraPosition.y< -1.46) {
        float cloud=smoothstep(1.46,mix(4.78,8.739,portrait),-cameraPosition.y);
        vec2 uv=screenUV();
        float along=uv.x+.041*view.y+.031*view.x;
        float mist=cloud*(1.-smoothstep(.431,.782,along));
        // Light reflected from the water column in the undercut. More
        // reaches the observer from far inside than from the exposed fins.
        float icicle=portrait*smoothstep(7.,18.,depth);
        float cavern=(1.-smoothstep(4.524,6.02,world.z))*(1.-.87*icicle);
        float inset=smoothstep(2.04,3.717,depth)*(1.-smoothstep(.779,.984,uv.x));
        mist+=cloud*(1.-mist)*inset*cavern*(.97-.918*window);
        float shadow=exp(-square((world.z-4.)*.24))*smoothstep(3.,6.46,depth);
        // Haze beneath the long teeth reflects mostly blue, with the
        // sea surface reflected along the exposed lip of the shelf.
        c=mix(c,vec3(.0,.323,.654),shadow*cloud*.38);
        float frost=smoothstep(.35,1.92,depth)*(1.-smoothstep(2.48,5.86,depth));
        c+=cloud*frost*vec3(.0,.048,.045)*sunward;
        // Above the shelf the fine grains scatter most at the sky
        // opening. At the lower edge distant cracks disappear first.
        float canopy=1.-smoothstep(.03,1.96,depth);
        float pool=smoothstep(5.5,9.,depth)*(1.-smoothstep(4.8,8.2,world.z));
        float surge=cloud*(1.-mist)*(.948*canopy+.714*pool*(1.-.883*icicle));
        mist+=surge;
        vec3 medium=column(uv);
        float facing=clamp(dot(n,view),0.,1.);
        float lightway=cloud*exp(-square((along-.703)*5.83)-square((uv.y-.319)*5.25));
        c+=lightway*vec3(.0,.05,.106)*(pulse+.35)*(1.-facing+.14);
        mist+=cloud*(1.-mist)*(.113+.15*lightway)*smoothstep(.12,2.4,depth);
        float strata=clamp(.24+ndl*.55+albedo.g*.84+.32*fresnel,0.,1.);
        c=mix(c,c*(.645+.692*strata)+vec3(.0,.155,.206)*strata,icicle);
        // A soft glancing reflection along the hanging arrises. Light
        // penetrates the waist. The sheltered side stays dark and blue.
        float front=(1.-portrait)*cloud;
        float fin=front*smoothstep(2.03,3.54,depth)*(1.-smoothstep(6.6,9.7,depth));
        float sail=smoothstep(.702,.982,albedo.g)*(.91+.134*ndl);
        vec3 key=vec3(.253,.067,.067)*sail*(.675+1.04*pulse);
        c+=key*fin;
        // The glacial lip is optically thin along a cut. More direct
        // sunlight reaches its interior than the blue wall behind.
        float blade=front*smoothstep(4.77,6.97,world.z)*smoothstep(1.7,3.2,depth)*
          (1.-smoothstep(3.44,5.14,depth));
        c+=blade*sail*vec3(.117,.112,.046);
        c+=vec3(.0,.109,.04)*front*vein*(1.-smoothstep(-9.,-6.,world.x));
        // Long, pale overhangs frame the entrance to a blue cavern.
        float recess=fin*smoothstep(-6.71,-4.78,world.x)*(1.-sail);
        c*=1.-recess*vec3(.26,.39,.245);
        float edgeLight=front*smoothstep(7.43,8.83,world.z)*smoothstep(3.,4.7,depth)*(.8+.24*ndl);
        c+=edgeLight*vec3(.017,.233,.442)*smoothstep(.68,.932,albedo.g);
        float ceiling=front*(1.-smoothstep(.17,.341,uv.y));
        c-=vec3(.0,.142,.116)*ceiling;
        float frostLine=front*frost*(.52+.374*sunward)*(.81+.225*ndl);
        c+=frostLine*vec3(.115,.072,.054)*smoothstep(.69,.986,albedo.g);
        // Long, front-facing triangular walls lie between these breaks.
        // Let cool light shine through the edge closest to open water.
        float glass=front*smoothstep(2.84,4.41,depth)*(1.-smoothstep(5.31,7.88,depth));
        float facet=glass*max(0.,-.18+ndl+.193*fresnel+.35*albedo.g);
        c+=vec3(.135,.316,.291)*facet;
        c+=vec3(.0,.047,.142)*glass*vein;
        float cold=smoothstep(.22,.85,albedo.g)*(1.-smoothstep(-8.,-6.,world.x));
        c*=1.-vec3(.2,.214,.112)*cold*glass;
        float bergSurface=front*(1.-smoothstep(.15,.428,uv.y));
        c*=1.-vec3(.47,.259,.12)*bergSurface;
        float wall=glass*(1.-smoothstep(-6.48,-4.43,world.x));
        c+=vec3(.0,.091,.053)*wall*(1.-facing);
        float snowline=front*smoothstep(3.2,5.49,depth)*(1.-smoothstep(6.1,7.97,depth));
        c+=vec3(.131,.128,.081)*snowline*(.41+ndl*.13+fresnel*.217)*sail;
        // The narrow seracs sit at different distances below this
        // ledge. Scatter weakly through the quartz-blue shadow between them.
        float haze=front*exp(-square((world.x+8.54)*.64)-square((depth-4.34)*.83));
        mist+=haze*(1.-mist)*(.351+.176*pulse);
        // Silty water stays brighter around the illuminated wall. The
        // narrow ledges stand out crisply in this patch of open water.
        float delta=front*exp(-square((world.x+5.73)*.538)-square((depth-3.742)*.5));
        c+=vec3(.029,.157,.076)*delta*(.49+.263*pulse+.19*ndl);
        mist+=delta*(1.-mist)*(.183+.117*pulse);
        float lap=front*smoothstep(-6.19,-4.3,world.x)*smoothstep(3.,4.217,depth)*
          (1.-smoothstep(4.577,5.546,depth))*smoothstep(.642,.878,albedo.g);
        c+=vec3(.256,.171,.101)*lap*(.538+.293*ndl+.456*pulse);
        // The narrow edge presented to the sun on the descent has a
        // short optical path. Thick blue faces absorb its green return.
        float turn=fin*smoothstep(-7.35,-5.56,world.x);
        float fringe=turn*smoothstep(6.244,8.436,world.z);
        float fine=smoothstep(.71,.952,albedo.g);
        c+=vec3(.213,.157,.142)*fringe*fine*(1.06+.21*ndl+.49*pulse);
        float umber=turn*(1.-smoothstep(.42,.736,albedo.g));
        c*=1.-vec3(.45,.351,.297)*umber;
        c=mix(c,medium,mist);
      }
      gl_FragColor=vec4(c+dither(),1.);
    }`})}function lr(i,t,e,n,s,r=!1){let o=new Ai(new Float32Array(s*4),4);o.setUsage(Ne),n.setAttribute("stroke",o);let a=new Jt({uniforms:{...e,visibility:{value:1},deep:{value:0}},defines:r?{SILVER:1}:{},side:de,vertexShader:`
      attribute vec3 pigment;
      attribute vec4 stroke;
      #ifndef SILVER
        varying float underside;
        attribute float pectoral;
      #endif
      varying vec3 albedo,world;
      void main(){
        vec3 p=position;
        float phase=stroke.x;
        float u=clamp(p.x+.43,0.,1.);
        float tail=smoothstep(.15,1.08,u);
        float w=phase-5.3*u;
        float drive=stroke.y;
        float turn=stroke.z;
        // Wave amplitude increases toward the narrow caudal peduncle.
        float bend=(.009+.132*tail*tail)*drive*sin(w);
        #ifdef SILVER
          bend+=turn*tail;
          // Only the pectoral tips extend this far from the midline.
          float ray=smoothstep(.087,.132,abs(position.z));
          float strokePhase=phase*.58+position.z*2.35;
          p.z+=sign(position.z)*ray*.029*sin(strokePhase);
          p.y+=ray*.028*cos(strokePhase);
          p.x+=ray*.014*sin(strokePhase);
        #else
          bend+=turn*tail*tail;
        #endif
        p.z+=bend;
        p.x-=bend*bend*1.65*tail;
        p.y+=.007*tail*sin(w*.84);
        #ifndef SILVER
          underside=smoothstep(-.17,.386,-p.y+.223*max(0.,u-.4));
          float sweep=sin(phase*.68+position.z*6.);
          p.z+=sign(position.z)*pectoral*.047*sweep;
          p.y+=pectoral*.041*cos(phase*.68+position.z*6.);
          p.x+=pectoral*.024*sin(phase*.68+position.z*6.);
        #endif
        world=(modelMatrix*instanceMatrix*vec4(p,1.)).xyz;
        albedo=pigment*stroke.w;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }
    `,fragmentShader:`
      ${Ln}
      uniform float visibility,deep;
      #ifndef SILVER
        varying float underside;
      #endif
      varying vec3 albedo,world;
      void main(){
        float exposure=visibility;
        vec3 eye=cameraPosition-world;
        float distanceW=length(eye);
        vec3 v=normalize(eye);
        vec3 n=normalize(cross(dFdx(world),dFdy(world)));
        vec3 light=transmitted;
        float sunward=dot(light,n);
        float gloss=pow(max(0.,dot(n,normalize(light+v))),18.);
        float rim=pow(clamp(1.-dot(v,n),0.,1.),2.);
        #ifdef SILVER
          // Blue fill reflected from the water facing the ice carries
          // a much softer highlight than the sun on the plated scales.
          vec3 flake=normalize(vec3(.291,.67,.417)+v);
          float mirror=pow(max(dot(flake,n),0.),15.);
          vec3 c=albedo*(.558+.346*sunward);
          c+=vec3(.023,.166,.29)*(.35+.53*rim);
          float nearFish=1.-smoothstep(7.5,12.4,distanceW);
          c+=vec3(.55,.78,.96)*(gloss*.621+.387*mirror)*(1.-.49*nearFish);
          // Keep the eye dark even on a facet facing directly into the sun.
          if(albedo.r<.057)c=vec3(.012,.036,.088)+.13*vec3(gloss);
          vec3 fog=fogColor(-cameraPosition.y)*vec3(.13,1.13,1.12);
          float T=.9*exp(-.025*max(0.,distanceW-16.));
          T*=1.-smoothstep(39.,63.,distanceW);
          exposure*=mix(1.-smoothstep(25.,47.,distanceW)*.97,.83,deep);
          T=mix(T,.55-.183*portrait,deep);
          c+=vec3(.014,.22,.314)*deep;
          float pool=inBeam(world);
          float spec=(gloss+.51*mirror)*(.45+.681*pool);
          c=c*(.81+.483*pool)+spec*vec3(.182,.157,.045);
          float overhead=smoothstep(.139,.225,-v.y)*portrait;
          exposure*=1.-.956*overhead;
          exposure*=1.-portrait*(.92-.271*nearFish)*smoothstep(.15,.256,v.y);
          // The lower run recedes in the shadow of the front lip.
          float dusk=smoothstep(.143,.267,v.y)*(1.-portrait);
          exposure*=1.-(.84-.284*nearFish)*dusk;
          T*=1.-.56*dusk;
          // The nearest fish cross under the last sunlit layer.
          // Shade the planes of the back before dimming the eyes.
          float flank=smoothstep(.065,.18,albedo.r);
          c*=1.-.118*nearFish*flank;
          T*=1.-nearFish*flank*(.14+.112*smoothstep(.056,.178,v.y));
          T*=1.-.58*overhead;
        #else
          // Light through a warm band on the flank is scattered back
          // from beneath the scales. Cooler light reaches the underside.
          float gilt=smoothstep(.123,.387,albedo.r-albedo.b);
          float argent=smoothstep(.32,.68,albedo.b-albedo.r+.426)*smoothstep(.28,.65,albedo.g);
          vec3 c=albedo*(.878+.193*sunward);
          c+=albedo*vec3(.119,.017,.007)*gilt;
          c+=vec3(.116,.085,.064)*argent;
          c+=vec3(.018,.056,.117)*(rim+.23);
          c+=vec3(.22,.24,.26)*gloss+albedo*.171*inBeam(world);
          c+=albedo*vec3(.09,.071,.022)*sin(world.y*.98+world.z*.41+seconds*.85);
          vec3 fog=mix(vec3(.006,.541,.754),vec3(.016,.229,.475),underside);
          fog=mix(fog,fogColor(-cameraPosition.y),.46*smoothstep(17.,31.,distanceW));
          float T=(.938-.293*underside)*exp(-.026*max(0.,distanceW-13.31));
          exposure=smoothstep(1.6,4.9,-cameraPosition.y);
          T*=.49+.51*exposure;
          // Backlit from below, the silver and orange scales lose their
          // contrast before the fish passes over the reader.
          float portraitGate=1.-smoothstep(1.055,1.097,aspect);
          float zenith=smoothstep(.103,.211,-v.y)*portraitGate;
          T*=1.-.73*zenith;
          exposure*=1.-.995*zenith;
          exposure*=1.-.98*portraitGate*smoothstep(.144,.262,v.y);
        #endif
        // Scales stop the ray completely. Evaluate scattering on the ray
        // to the nearest surface before returning the colour. Never read
        // the fish on the other side of a flank through framebuffer blending.
        vec3 scales=mix(fog,c,T);
        if(exposure<1.)scales=mix(column(screenUV()),scales,exposure);
        gl_FragColor=vec4(scales,1.);
      }
    `}),c=new Je(n,a,s);return c.frustumCulled=!1,c.name=t,c.instanceMatrix.setUsage(Ne),i.add(c),{mesh:c,stroke:o}}function Pg(){let i=[[[-.396,.013,0],[-.412,-.001,.012],[-.433,-.025,.01],[-.422,-.036,.01],[-.418,-.042,0]],[[-.293,.053,0],[-.319,.032,.039],[-.315,-.002,.049],[-.326,-.043,.032],[-.328,-.064,0]],[[-.216,.073,0],[-.19,.049,.051],[-.194,.003,.071],[-.21,-.064,.052],[-.232,-.091,0]],[[-.061,.109,0],[.019,.063,.061],[-.032,.011,.087],[-.051,-.071,.058],[-.09,-.105,0]],[[.132,.081,0],[.174,.043,.041],[.103,.006,.071],[.137,-.047,.042],[.132,-.068,0]],[[.272,.031,0],[.292,.022,.021],[.277,.004,.03],[.254,-.028,.02],[.237,-.043,0]],[[.353,.016,0],[.37,.012,.008],[.351,.002,.013],[.363,-.014,.01],[.345,-.019,0]]],t=[15532031,12641023,10538239,8041962,5673418,3502e3,2314117,1916276],e=["12 20 34 55","21 13 43 46","01 12 35 56","13 02 34 66","23 12 44 57","03 22 35 64"],n=new Ee;for(let s of[-1,1]){let r=(O,L,z=0)=>[O,L,z*s],o=i.map(O=>O.map(L=>r(...L)));for(let O=1;O<o.length;O++){let L=o[O-1],z=o[O];e[O-1].split(" ").forEach(([N,Y],j)=>{let Z=[L[j],z[j],z[j+1],L[j+1]];(O+j)%2&&Z.push(Z.shift()),n.quad(...Z,t[N],t[Y])})}let[a,c,l,u,h]=o[0],d=r(-.445,-.022);n.tri(a,c,d,t[1]).tri(c,l,d,t[2]).tri(l,u,d,467267).tri(u,h,d,t[4]).tri(d,r(-.418,-.036,.017),r(-.34,-.041,.035),463661);let[,p,g,x]=o[2],m=r(-.174,-.005,.074);n.tri(p,g,m,t[4]).tri(g,x,m,t[6]),n.ellipsoid(r(-.307,.004,.049),[.031,.03,.013],5276853,8,4).ellipsoid(r(-.309,.005,.056),[.024,.025,.014],202029,8,4).ellipsoid(r(-.314,.014,.069),[.007,.007,.003],15465983,6,3);let[f,,y,,b]=o.at(-1),v=r(.423,-.002),S=r(.553,.128),w=r(.516,-.125),C=r(.397,.018,.012),I=r(.411,-.031,.012);n.tri(f,S,C,t[2]).tri(C,S,v,t[4]).tri(C,v,y,t[5]).tri(y,f,C,t[3]).tri(y,I,v,t[6]).tri(v,I,w,t[5]).tri(b,w,I,t[6]).tri(b,y,I,t[4]);let M=r(.103,.171),_=r(.102,.102,.016);n.tri(r(-.033,.089,.009),M,_,t[1]).tri(M,r(.173,.046),_,t[3]).tri(r(.019,.084),_,r(.173,.046),t[4]).tri(r(.152,-.05,.011),r(.263,-.087),r(.274,-.018,.012),t[5]);let E=r(-.165,-.025,.069),R=r(-.064,-.074,.108),U=r(.022,-.121,.132),F=r(-.126,-.069,.065);n.tri(E,R,F,t[4]).tri(E,R,U,t[3]).tri(F,R,U,t[5]).tri(F,E,U,t[6])}return n.geometry()}function Tu(i=!1){if(i)return Pg();let t=new Ee,e=[16449535,14677247,12050943,8627918,4744600,3364748];for(let n of[-1,1]){let s=(f,y,b=0)=>[f,y,n*b],r=s(-.431,-.018),o=s(-.22,.024,.057),a=s(-.237,.072),c=s(-.271,-.078);t.tri(r,a,o,e[1]).tri(r,o,c,e[3]);let l=s(-.08,.105),u=s(.054,.021,.081),h=s(-.06,-.101),d=s(.107,-.067),p=s(.352,.021),g=s(.352,-.029),x=s(.308,0,.026);t.tri(a,l,o,e[0]).tri(o,l,u,e[1]).tri(o,u,h,e[2]).tri(o,h,c,e[3]).tri(h,u,d,e[3]).tri(u,d,x,e[3]).tri(x,l,u,e[1]).tri(x,p,l,e[2]).tri(x,d,g,e[4]).tri(p,x,g,e[4]).tri(g,p,s(.421,0,.019),e[3]).tri(p,s(.421,0,.019),s(.55,.126),e[2]).tri(g,s(.421,0,.019),s(.55,-.126),e[3]).tri(s(-.127,.074,.024),s(.038,.172),s(.016,.064,.03),e[2]).tri(s(-.146,-.015,.065),s(-.115,-.057,.05),s(.022,-.124,.126),e[4]);let m=s(-.312,.009,.038);t.tri(s(-.332,.014,.032),m,s(-.31,.026,.039),465204).tri(s(-.332,.014,.032),s(-.315,-.009,.038),m,730175)}return t.geometry()}var Lg=[[.743,.18,4.6],[.623,.224,5.7],[.566,.369,5.9],[.605,.514,6.1],[.683,.598,5.7],[.786,.563,5.2],[.815,.45,4.1],[.782,.362,2.3],[.687,.351,-.65],[.652,.445,-3.3],[.646,.523,-7.7],[.65,.422,-11.2],[.718,.316,-9.7],[.808,.317,-4.8],[.893,.357,5.3],[.905,.47,10.2],[.869,.593,12.2],[.793,.656,15.2],[.72,.699,14.9],[.595,.773,9.1],[.482,.922,-1.36],[.819,.884,-15.5],[.984,.688,-24.7],[1.032,.245,-22.3],[.927,.086,-12.6]],Dg=[[.732,.327,-17],[.665,.345,-16],[.636,.425,-16],[.641,.536,-18.5],[.71,.603,-22],[.825,.54,-23],[.875,.411,-20],[.802,.309,-15.8]],Ug=[[1.052,.387],[.748,.414],[.419,.456],[.233,.528],[.329,.603],[.623,.631],[1.063,.592],[1.075,.502],[.826,.455],[.562,.496],[.486,.574],[.594,.589],[.88,.503],[1.253,.51],[1.397,.575],[1.17,.611],[.936,.625],[.811,.672],[.587,.709],[.301,.763],[.028,.914],[.652,1.19],[1.356,.824],[1.549,.381],[1.327,.368]],Ie=1024;function Fg(i,t){let e=(t?Dg:Lg).map(([g,x,m],f)=>{m*=1-(t?.116:.225)*i.portrait;let[y,b]=t?[.899+(g-.734)*3.354+(x-.5)*.188,.532+(x-.47)*.471-(g-.74)*.286]:Ug[f],v=Re(i,3,m,g,x,y,b);return ft(v.x,v.y,v.z)});e=e.map((g,x)=>{let m=e[(x+e.length-1)%e.length].clone().add(e[(x+1)%e.length]).multiplyScalar(.5);return g.clone().lerp(m,.28*(1-i.portrait))});for(let g=0;g<4;g++)e=e.flatMap((x,m)=>{let f=e[(m+1)%e.length],y=e[(m+e.length-1)%e.length].clone().add(f).multiplyScalar(.5);return[x.clone().lerp(y,.25),x.clone().lerp(f,.5)]});let n=new Ri(e,!0,"centripetal");n.arcLengthDivisions=Ie*2;let s=n.getSpacedPoints(Ie);n.getTangentAt=(g,x=ft())=>{let m=Math.round(g*Ie);return x.subVectors(s[(m+2)%Ie],s[(m+Ie-2)%Ie]).normalize()};let{normals:r,binormals:o,tangents:a}=n.computeFrenetFrames(Ie,!0),c=n.getLength()/Ie,l=a.map((g,x)=>{let m=a[(x+Ie-2)%Ie];return a[(x+2)%Ie].clone().sub(m).multiplyScalar(.25/c)}),u=l.map((g,x)=>{let m=0;for(let y=-18;y<=18;y++){let b=.52+.48*Math.cos(Math.PI*y/18);m=Math.max(m,b*l[(x+Ie+y)%Ie].length())}let f=m*Tt(.81,.623,i.portrait);return 1/Math.sqrt(1+2.7*f*f)}),h=[0],d=[];for(let g=0;g<Ie;g++){let x=t?0:i.portrait,m=.527+.473*nt(-12,3,s[g].z)+x*(.411*nt(-13,2,s[g].z)*(1-nt(5,14,s[g].z))-.281*(1-nt(-15,-9,s[g].z)));h.push(h[g]+m*(.415+.585*u[g]))}for(let g=0,x=0;g<=Ie;g++){let m=g/Ie*h[Ie];for(;x<Ie-1&&m>h[x+1];)x++;d.push(x+(m-h[x])/(h[x+1]-h[x]))}let p=c*h[Ie];return{path:s,normals:r,binormals:o,tangents:a,taper:u,indices:d,length:p,curvature:l}}function Ng(i,t=!1){let e=t?376:962,n=We(i+573),s=Array.from({length:e},(_,E)=>({start:(E+n()*.83)/e,phase:n()*ie,lane:2.399963*E,radius:.045+Math.sqrt(n()),pace:.56+.5*n(),length:.79+n()*.43,position:ft(),tangent:ft(),direction:ft(),delta:ft()})),r=ft(),o=ft(),a=ft(),c=ft(),l=new Uint16Array(e*64),u=new Int16Array(e),h=new Map,d=[];for(let _=-1;_<=1;_++)for(let E=-1;E<=1;E++)for(let R=-1;R<=1;R++)d.push(R+1024*E+1048576*_);let p,g,x,m,f,y;function b(_){y=_.portrait,p=Fg(_,t),m=_.x[3],f=_.y[3];for(let E of w)E.key=NaN;g=Tt(.717*Math.min(1,.52+_.aspect*.28),Tt(.479,.59,nt(.49,.91,_.aspect)),_.portrait)*Math.min(1.09,_.gate[3]/.675),t&&(g*=Tt(.873,.925,_.portrait)),x=g*(t?.635:1.12)}function v(_){let{path:E,normals:R,binormals:U,tangents:F,taper:O,indices:L,length:z}=p;for(let Z of s){let lt=_*Z.pace+Z.phase,At=_*.53-Z.start*ie*4,Ot=g*(.134*Math.sin(lt*.61)+.258*Math.sin(At)),St=Z.start+(_*x+Ot)/z,q=(St-Math.floor(St))*Ie,$=Math.floor(q),at=Tt(L[$],L[$+1],q-$),ht=Math.floor(at),dt=ht+1,Pt=at-ht;Z.position.lerpVectors(E[ht],E[dt],Pt),Z.tangent.lerpVectors(F[ht],F[dt],Pt).normalize(),r.lerpVectors(R[ht],R[dt],Pt),o.lerpVectors(U[ht],U[dt],Pt);let te=ie*3*St-_*.59,D=g*((t?1.64:1.31)+.202*y+.101*Math.sin(At)+.154*Math.sin(te)),Wt=Z.lane+.132*Math.sin(lt*.51)+.26*Math.sin(te),Ut=Z.radius*(1+.084*Math.sin(lt*.73));a.copy(r).multiplyScalar(D*(Math.cos(Wt)*Ut+.14*Math.sin(te))).addScaledVector(o,D*(Math.sin(Wt)*Ut+.11*Math.cos(te))),c.set(0,0,1).addScaledVector(Z.tangent,-Z.tangent.z),a.multiplyScalar(.751+.038*y).addScaledVector(c,(.67+.07*y)*c.dot(a));let Ft=Tt(O[ht],O[dt],Pt);c.lerpVectors(p.curvature[ht],p.curvature[dt],Pt).normalize(),a.addScaledVector(c,(Ft-1)*Math.max(0,c.dot(a))),Z.position.addScaledVector(a,.41+.59*Ft);let gt=Z.position,ne=gt.x-m,yt=gt.y-f,ve=(t?.112:.157)*_+.164*gt.z+.101*yt,oe=_*(t?.123:.194)+ne*.243-gt.z*.097;gt.x+=g*(1.09*Math.sin(ve)+.38*Math.sin(.71*oe)),gt.y+=g*(1.16*Math.sin(oe)+.043*ne*Math.cos(ve)),gt.z+=g*(.72*Math.cos(.82*oe)+.72*Math.sin(ve)),Z.direction.copy(Z.tangent),Z.delta.setScalar(0),Z.beat=lt*14.5+.7*Math.sin(At),Z.roll=.38*Math.sin(te)+.24*Math.sin(lt*1.3)+.2*Math.sin(At)}let N=0,Y=g*g;h.clear();let j=2.8*g;for(let Z=0;Z<e;Z++){let lt=s[Z],{x:At,y:Ot,z:St}=lt.position,q=Math.floor(At/j)+1024*Math.floor(Ot/j)+1048576*Math.floor(St/j);for(let $ of d)for(let at=h.get(q+$)??-1;at>=0;at=u[at]){let ht=s[at];a.subVectors(ht.position,lt.position);let dt=a.lengthSq()/Y;if(dt>7.84)continue;let Pt=(1-dt/7.84)*nt(-.1,.86,lt.tangent.dot(ht.tangent));lt.direction.addScaledVector(ht.tangent,.15*Pt),ht.direction.addScaledVector(lt.tangent,.15*Pt),dt<2.64&&(l[N++]=Z,l[N++]=at);let te=.014*Pt*nt(.8,2,Math.sqrt(dt));lt.delta.addScaledVector(a,te),ht.delta.addScaledVector(a,-te)}u[Z]=h.get(q)??-1,h.set(q,Z)}for(let Z of s)Z.position.add(Z.delta),Z.direction.normalize().addScaledVector(Z.delta,.31/g).normalize();for(let Z=0;Z<4;Z++)for(let lt=0;lt<N;lt+=2){let At=s[l[lt]],Ot=s[l[lt+1]];a.subVectors(Ot.position,At.position),c.addVectors(At.direction,Ot.direction).normalize();let St=c.dot(a),q=nt(.03,.94,At.direction.dot(Ot.direction)),$=.858*q,at=a.lengthSq()-$*St*St,ht=(.225+.25*(1-q))*g*(At.length+Ot.length);if(at>=ht*ht)continue;let dt=a.addScaledVector(c,-$*St),Pt=Math.sqrt(at),te=.47*(ht-Pt)*Pt/Math.max(1e-4,dt.lengthSq());At.position.addScaledVector(dt,-te),Ot.position.addScaledVector(dt,te)}}let S=.29,w=Array.from({length:4},()=>({key:NaN,data:new Float32Array(e*8)}));function C(_){let E=w[_&3];if(E.key===_)return E.data;v(_*S),E.key=_;for(let R=0;R<e;R++){let U=s[R];U.position.toArray(E.data,R*8),U.direction.toArray(E.data,R*8+3),E.data[R*8+6]=U.roll,E.data[R*8+7]=U.beat}return E.data}function I(_){let E=Math.floor(_/S),R=_/S-E,U=[C(E-1),C(E),C(E+1),C(E+2)],F=[(1-R)**3/6,(4-6*R*R+3*R**3)/6,(1+3*R+3*R*R-3*R**3)/6,R**3/6],O=[-((1-R)**2)/2,1.5*R*R-2*R,.5+R-1.5*R*R,R*R*.5];for(let L=0;L<e;L++){let z=s[L];z.position.setScalar(0),z.direction.setScalar(0),z.roll=z.beat=0,a.setScalar(0);for(let N=0;N<4;N++){let Y=U[N];r.fromArray(Y,L*8),z.position.addScaledVector(r,F[N]),a.addScaledVector(r,O[N]),z.direction.addScaledVector(o.fromArray(Y,L*8+3),F[N]),z.roll+=Y[L*8+6]*F[N],z.beat+=Y[L*8+7]*F[N]}z.direction.lerp(a.normalize(),.589+.052*y).normalize()}for(let L=0;L<e;L++){let z=s[L];for(let N=1;N<=6;N++){let Y=s[(L+N)%e],j=a.subVectors(z.position,Y.position).lengthSq();if(j>g*g*1.6)continue;let Z=a.dot(z.direction),lt=a.dot(Y.direction),At=Z*Z>lt*lt?z:Y,Ot=At===z?Z:lt,St=j-.89*Ot*Ot,q=.128*g*(z.length+Y.length);if(St>=q*q)continue;let $=a.addScaledVector(At.direction,-.89*Ot),at=.482*(q-Math.sqrt(St))*Math.sqrt(St)/Math.max(1e-4,$.lengthSq());z.position.addScaledVector($,at),Y.position.addScaledVector($,-at)}}return g}function M(_){let E=Math.floor(_/S)-1;for(let R=E;R<=E+3;R++)if(w[R&3].key!==R){C(R);break}}return{members:s,reframe:b,solve:I,prepare:M}}function $c(i,t,e,n=!1){let s=Ng(e+(n?113:0),n),r=s.members.length,{mesh:o,stroke:a}=lr(i,n?"Gorgo lontano":"Banco di aringhe",t,Tu(),r,!0);o.material.uniforms.deep.value=n?1:0;let c=new we,l,u=0;return{reframe(h){s.reframe(h),u=0,l=h.y[3]},update(h,d,p,g){let x=Math.abs(h-l),m=n?11.2:18,f=1-nt(n?3:6,m,x);o.visible=p&&f>0;let y=x<u-.006;if(u=x,!o.visible){p&&y&&x<m+(n?11:10.5)&&s.prepare(d);return}let b=0,v=s.solve(d);for(let S=0;S<r;S++){let w=s.members[S];if(g&&!g(w.position,v*w.length))continue;let C=w.direction;c.position.copy(w.position),c.scale.set(v*w.length,.85*v*w.length,.96*v*w.length),c.rotation.set(w.roll,Math.atan2(C.z,-C.x),-Math.asin(C.y),"YZX"),c.updateMatrix(),o.setMatrixAt(b,c.matrix),a.setXYZW(b++,w.beat,.68+.17*Math.sin(w.phase+d*1.17),-.045*w.roll,.89+.18*w.pace)}o.visible=(o.count=b)>0,o.material.uniforms.visibility.value=f,a.needsUpdate=o.instanceMatrix.needsUpdate=!0}}}function Eu(i,t,e){let n=We(e+773),s=[25,18,14],r=s.flatMap((g,x)=>Array.from({length:g},(m,f)=>({lane:x,phase:ie*(f+.22*n())/g+.189*x,delay:n()*8,scale:.84+n()*.22}))),{mesh:o,stroke:a}=lr(i,"Avanguardia del banco",t,Tu(!0),r.length,!0),c=new we,l=ft(),u=ft(),h,d;function p(g,x,m){let{centre:f,rx:y,ry:b,speed:v,tilt:S}=d[x.lane],w=x.phase+m*v+.013*Math.sin(m*.73+x.delay)+.023*Math.sin(m*.39+x.phase);return g.set(f.x-y*Math.sin(w),f.y+b*Math.cos(w)-S*y*Math.sin(w)+.024*b*Math.sin(1.53*w+.69*m+x.delay),f.z+.263*Math.sin(1.61*w+x.delay+m*.29))}return{reframe(g){h=g.y[3],d=s.map((x,m)=>{let f=Tt(17.9+m*1.45,14.94+m*2.503,g.portrait),y=Re(g,3,f,1.006+.033*m,1.05+.054*m,1.108+.046*m,1.078+.055*m),b=y.width*Tt(.488,1.536+.036*m,g.portrait),v=y.height*Tt(.493,.512+.036*m,g.portrait);return{centre:y,rx:b,ry:v,speed:.117-.009*m,tilt:g.portrait*(.192+.027*m),length:y.width*(g.portrait?(.098+.054*m)*Math.min(1,.603/g.aspect):(.054+.031*m+.006*m*m)*Math.min(1,1.756/g.aspect))}})},update(g,x,m,f){let y=1-nt(1.92,g<h?10.86:6.35,Math.abs(g-h));if(o.visible=m&&y>0,!o.visible)return;o.material.uniforms.visibility.value=y;let b=0;for(let v=0;v<r.length;v++){let S=r[v];p(c.position,S,x),!(f&&!f(c.position,d[S.lane].length*S.scale))&&(p(l,S,x+.18).sub(p(u,S,x-.069)).normalize(),c.scale.setScalar(d[S.lane].length*S.scale),c.rotation.set(.19*Math.sin(.82*x+S.delay),Math.atan2(l.z,-l.x),-Math.asin(l.y),"YZX"),c.updateMatrix(),o.setMatrixAt(b,c.matrix),a.setXYZW(b++,x*(7.6+.53*S.delay)+S.phase+S.delay,.52+.13*Math.cos(x*1.9+S.phase),0,1.08))}o.visible=(o.count=b)>0,a.needsUpdate=o.instanceMatrix.needsUpdate=!0}}}var Q=[10936053,6921926,4417930,4215148,3227221,2699075,1909812,1251363,725017,461586],se=[16769913,16755744,16738568,15944196,10238221,7811089,4071451,2366499];function fi(i,t,e,n,s,r=12,o=.054){let a=t.map(l=>l.map((u,h)=>Tt(u,e[h],o)+(h===2?s*1.6:0))),c=t.map(([l,u,h])=>[l,u,h-s*r]);for(let l=0;l<t.length;l++){let u=(l+1)%t.length,h=n[l%n.length];if(i.distant){i.tri(t[l],t[u],e,h).quad(c[l],c[u],t[u],t[l],Q[8],Q[7]);continue}i.tri(a[l],a[u],e,h).quad(t[l],t[u],a[u],a[l],Ae(h,1.34),Ae(h,1.29)).quad(c[l],c[u],t[u],t[l],Q[8],Q[7]),l>1&&i.tri(c[0],c[l-1],c[l],Q[9])}}function xa(i,t=null){return new Jt({uniforms:{...i,rigidity:{value:t},lamp:{value:1},opacity:{value:1}},defines:t?{SERVO:1}:{},side:de,vertexShader:`
      attribute vec3 pigment;
      varying vec3 world,albedo;
      varying float intensity;
      #ifdef SERVO
        attribute float segment;
        uniform mat4 rigidity[12];
      #endif
      void main(){
        albedo=pigment;
        #ifdef SERVO
          world=(modelMatrix*rigidity[int(segment)]*vec4(position,1.)).xyz;
          intensity=1.;
        #else
          world=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
          intensity=instanceColor.r;
        #endif
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }
    `,fragmentShader:`
      ${Yn}
      ${_s}
      uniform float lamp,opacity;
      varying vec3 world,albedo;
      varying float intensity;
      void main(){
        vec3 eye=cameraPosition-world;
        vec3 v=normalize(eye);
        vec3 n=normalize(cross(dFdx(world),dFdy(world)));
        vec3 r=reflect(-v,n);
        float fr=pow(1.-clamp(dot(n,v),0.,1.),2.46);
        float alloy=smoothstep(.03,.38,albedo.b);
        // The hull picks up a little cold ambient return at grazing
        // angles. Polished metal reflects the broad, occluded source
        // beneath the last pressure shelf. No sunlight reaches this depth.
        float key=smoothstep(-.216,.864,n.y);
        float glaze=smoothstep(.45,.934,r.y+.21*r.z);
        float bevel=exp(-square((r.y-.69)*7.3))*(.4+.6*smoothstep(-.21,.53,-r.x));
        vec3 c=albedo*(.342+.492*key);
        c+=vec3(.16,.343,.524)*(glaze*.416+.36*bevel+fr*.35)*alloy;
        vec3 direction=normalize(deepLight.xyz-world);
        float warmth=emission.z*(.086+2.32*localPower(world,deepLight));
        float underneath=clamp(dot(n,direction)*.91+.173,0.,1.);
        float reflection=pow(max(0.,dot(r,direction)),5.);
        float sheen=warmth*(.15+.85*alloy)*(.476*underneath+.776*reflection+.174*fr);
        c+=vec3(.586,.155,.037)*sheen;
        c+=vec3(.496,.268,.086)*sheen*reflection;
        float emissive=smoothstep(.41,.89,albedo.r)*(1.-smoothstep(.10,.51,albedo.b));
        c=mix(c,albedo*lamp*(.845+.08*key),emissive);
        float range=length(eye);
        float transfer=exp(-.037*max(0.,range-16.));
        transfer*=intensity*opacity;
        // Look-down rays pass through more of the murk. Let a link
        // recede into it before crossing the portrait reading margin.
        vec2 uv=screenUV();
        transfer*=1.-.953*portrait*smoothstep(.71,.828,uv.y);
        vec3 dark=vec3(.001,.003,.009)+scatteredLight(uv)+dither();
        gl_FragColor=vec4(mix(dark,c,min(1.,transfer)),1.);
      }
    `})}var{sin:ki,cos:hr}=Math,Au=[{z:14.3,count:29,period:10.725,phase:.68,gain:1,curve:[[.472,1.173,-.088,1.186,-1.1],[.517,1.012,-.082,.989,-.75],[.562,.856,-.093,.83,-.2],[.538,.747,.026,.673,.38],[.505,.639,.003,.573,1.02],[.503,.548,.056,.503,1.03],[.53,.468,.165,.465,.231],[.549,.45,.248,.483,-.25],[.555,.487,.267,.518,-.63]]},{z:3.46,hook:!0,count:25,period:13.21,phase:3.11,gain:.935,curve:[[.846,1.141,1.147,1.128,1.29],[.875,1.022,1.095,.92,.72],[.899,.965,1.054,.835,.23],[.877,.904,.96,.766,-.79],[.825,.873,.883,.72,-1.03],[.808,.8,.884,.66,-1.64],[.771,.752,.916,.573,-.78],[.719,.719,.86,.514,.01],[.669,.731,.801,.51,1.52],[.654,.801,.774,.525,1.84]]},{z:-15.25,count:31,period:8.83,phase:1.75,gain:.586,curve:[[1.135,.892,1.204,1.139,.64],[1.046,.78,1.138,.916,1.54],[.994,.644,1.07,.767,1.53],[.969,.55,1.014,.683,.1],[.982,.445,.982,.565,-1.62],[.978,.27,.906,.481,-.47],[.91,.184,.812,.438,1.2],[.837,.135,.729,.436,2.1],[.793,.163,.658,.445,2.75]]}];function Og(){let i=new Ee,t=[[-.59,1],[.59,1],[1,.59],[1,-.59],[.59,-1],[-.59,-1],[-1,-.59],[-1,.59]],e,n=[3,4,5,4,3,3,4,2];for(let[r,o,a]of[[.126,.648,8],[.201,.96,4],[.234,1,-1],[.694,.956,2],[.729,.906,7],[.75,.871,11],[.809,.834,5],[.874,.543,8]]){let c=t.map(([l,u])=>[l*o,r,u*o]);e&&i.join(e,c,l=>a===11?se[2]:Q[a<0?n[l]:a]),e=c}i.rod([0,-.074,0],[0,1.074,0],.49,.483,Q[6],8).ellipsoid([0,0,0],[.703,.146,.703],Q[7],8,4).rod([0,.058,0],[0,.113,0],.694,.65,se[3],8).rod([0,.102,0],[0,.161,0],.647,.597,Q[3],8);for(let r of[-1,1]){let o=(a,c,l,u,h)=>{let d=i.positions.length;i.rod([0,.458,r*a],[0,.458,r*c],l,u,h,7);for(let p=d+1;p<i.positions.length;p+=3)i.positions[p]=.458+(i.positions[p]-.458)*.376};o(.89,1.017,.285,.247,Q[6]),o(1.015,1.052,.204,.171,Q[7]),o(1.05,1.074,.136,.112,se[1])}let s=i.geometry();return s.deleteAttribute("normal"),s}var Cu=.564;function Bg(i,t){let{curve:e,count:n,z:s}=t,r=e.map(([h,d,p,g,x],m)=>{let f=Re(i,7,s+x,h,d,p,g);if(!t.hook){let y=s<0?.055:.035;f.y-=i.commandClearance*y*f.height*nt(2,5,m),s<0&&(f.x+=i.commandClearance*.119*f.width*nt(3,8,m))}return t.hook&&(f.y-=nt(1.81,2.44,i.aspect)*.055*f.height*nt(3,7,m)),ft(f.x,f.y,f.z)}),o=new Ri(r);o.arcLengthDivisions=460;let a=o.getLength()/n,c=o.getPointAt(0),l=[],u=c;for(let h=0;h<n;h++){let d=o.getPointAt((h+1)/n),p=d.clone().sub(u).normalize(),g=h/(n-1),x=a*(.574-.267*g-.147*g**5)*(t.gain>.9?1:.664);l.push({f:g,rest:p,radius:x,point:ft(),axis:ft(),transform:new jt}),u=d}return{...t,segments:l,origin:c,length:a,end:ft()}}var zg=ft(0,0,1),Jc=ft(),Ru=ft(),Kc=ft(),Iu=new ln;function kg(i,t){let{segments:e,period:n,phase:s,length:r}=i,o=t*ie/n+s,a;i.end.copy(i.origin);for(let{point:c,axis:l,rest:u,radius:h,transform:d,f:p}of e){let g=o-p*6.12+.128*ki(o*.593-1.42*p),x=(.051+.16*p*p)*ki(g)+(.022+.022*p)*hr(.64*o-4.1*p+s),m=.092*ki(g+.67)+.069*p*ki(o*.8-2.37*p);l.set(u.x*hr(x)-u.y*ki(x),u.y*hr(x)+u.x*ki(x),u.z+m).normalize(),a&&a.dot(l)<hr(Cu)&&(Kc.crossVectors(a,l).normalize(),l.copy(a).applyAxisAngle(Kc,Cu)),c.copy(i.end),i.end.addScaledVector(l,r),Iu.setFromAxisAngle(l,.094*ki(g-1.2)+.113*hr(p*6+s)),Jc.crossVectors(l,zg).normalize().applyQuaternion(Iu),Ru.crossVectors(Jc,l),d.makeBasis(Jc.multiplyScalar(h),Kc.copy(l).multiplyScalar(r),Ru.multiplyScalar(h)).setPosition(c),a=l}}function Pu(i,t,e){let n=Au.reduce((h,d)=>h+d.count,0),s=Og(),r=xa(t),o=new Je(s,r,n);o.instanceMatrix.setUsage(Ne),o.frustumCulled=!1,o.name="Tentacoli articolati",i.add(o);let a=new Yt,c=ft();o.setColorAt(0,a),o.instanceColor.setUsage(Ne);let l,u;return{get arms(){return l},reframe(h){l=Au.map(d=>Bg(h,d)),u=h.y[7]},update(h,d,p,g){if(o.visible=p&&h-u<36,!o.visible)return;let x=0;for(let m of l){let f=m.gain*t.flooded.value*(1-nt(.25,.68,(h-u)/(27.8-m.z)));if(f<.001)continue;a.setRGB(f,f,f),kg(m,d);let y=0;for(let{point:b,transform:v,radius:S}of m.segments)y++%2===0&&m.gain>.9&&(c.set(0,.458,1.093).applyMatrix4(v),(!g||g(c,S*2))&&e.light(c,S*1.8,[1,.38,.07],.212*f)),!(g&&!g(b,m.length*1.29))&&(o.setMatrixAt(x,v),o.setColorAt(x++,a))}o.visible=(o.count=x)>0,x&&(o.instanceMatrix.needsUpdate=o.instanceColor.needsUpdate=!0)}}}function bs(i,t,e,n,s,r=!1){let o=r?4:6,a=ft(...e).sub(ft(...t)).normalize(),c=ft(a.y,-a.x,0).normalize(),l=c.clone().cross(a),u=(g,x,m)=>Array.from({length:o},(f,y)=>{let b=ie*(y+.1)/o;return t.map((v,S)=>Tt(v,e[S],g)+x*(c.getComponent(S)*Math.cos(b)+l.getComponent(S)*.7*Math.sin(b))-(S?0:m))}),h=u(0,n,0),d=u(.39,n*.625,r?0:n*.732),p=u(.69,n*.312,r?0:n*.574);i.join(h,d,(g,x)=>Ae(s,.66+.126*x+.27*(g%2))),i.join(d,p,(g,x)=>Ae(s,.775+.156*x+.19*(g%2)));for(let g=0;g<o;g++)i.tri(p[g],p[(g+1)%o],e,Ae(s,1.15),s,Ae(s,1.35))}var{cos:Qc,sin:De}=Math,Lu=[1170,446],Xe=(i,t,e=0)=>[i-Lu[0],Lu[1]-t,e],Vg=Xe(1003,512),Hg=Xe(1502,401);function Zn(i,t,e,n,s,r,o=!1){let a=(c,l,u,h,d,p=12)=>i.rod(t(e,n,s+r*c),t(e,n,s+r*l),r*u,r*h,d,p);if(i.distant){(o||r>25)&&a(-.58,.4,1,.92,o?se[1]:Q[5],7);return}a(-.58,.04,1.05,1,Q[8]),a(.04,.18,1,.92,o?se[4]:Q[2]),a(.18,.24,.89,.86,o?se[6]:Q[3]),a(.24,.305,.72,.72,o?se[1]:Q[8]),a(.305,.362,.61,.55,o?se[2]:Q[5]),a(.362,.404,.49,.39,o?se[1]:Q[2],9),a(.404,.491,.31,.28,o?se[0]:Q[6],7)}function Gg(i,t,e){let n=(o,a,c,l)=>fi(i,o.map(u=>t(...u)),t(...a),c,e,l),s=[[[658,405],[702,369],[779,339],[925,291],[1046,268],[1142,304]],[[689,417,74],[701,372,89],[808,351,113],[926,317,121],[1043,338,126],[1094,369,116]],[[885,436,108],[889,387,123],[901,365,136],[975,355,148],[1044,406,147],[1102,425,131]],[[959,491,96],[977,478,116],[995,457,142],[1040,427,149],[1083,472,149],[1117,476,137]]].map(o=>o.map(a=>t(...a)));for(let o=1;o<s.length;o++)for(let a=1;a<s[o].length;a++){let c=s[o-1],l=s[o];i.quad(c[a-1],c[a],l[a],l[a-1],Q[5+o],Q[6+o])}i.tri(t(658,405),t(689,417,74),t(882,423),Q[8]).tri(t(689,417,74),t(885,436,108),t(882,423),Q[8]).quad(t(885,436,108),t(959,491,96),t(1048,546,80),t(1003,511),Q[9]),n([[665,409,16],[685,383,51],[737,371,111],[846,407,144],[902,386,139],[880,451,143],[756,428,111]],[785,404,166],[Q[2],Q[3],Q[3],Q[4],Q[4],Q[6],Q[5]],44),n([[695,375,43],[734,350,68],[895,295,99],[863,375,154],[812,339,151],[760,384,145]],[763,356,153],[Q[1],Q[1],Q[3],Q[5],Q[4],Q[2]],28),n([[866,381,159],[927,306,121],[1075,272,114],[1013,341,192],[1072,422,177]],[987,350,195],[Q[3],Q[2],Q[3],Q[4],Q[4]],31),n([[889,339,162],[915,300,124],[1013,276,121],[963,307,153]],[942,320,173],[Q[2],Q[1],Q[3],Q[6]]),n([[730,355,36],[923,289,0],[900,323,80]],[795,342,83],[Q[1],Q[2],Q[1]],22),n([[946,421,157],[1008,406,143],[1041,424,138],[1024,455,167]],[990,445,173],[Q[6],Q[7],se[6],se[5]],12),n([[665,409,16],[676,381,51],[747,349,75],[790,344,81],[737,383,122],[746,423,105]],[702,393,116],[Q[4],Q[1],Q[1],Q[3],Q[4],Q[5]],25);let r=[[[1032,286],[1052,369,118],[1087,454,149],[1046,564,138],[1037,602]],[[1114,302],[1133,383,117],[1156,466,148],[1114,564,126],[1107,593]],[[1177,311],[1189,381,103],[1210,457,116],[1161,555,91],[1141,576]]].map(o=>o.map(a=>t(...a)));for(let o=1;o<r.length;o++)for(let a=1;a<5;a++){let c=r[o-1],l=r[o];i.quad(c[a-1],c[a],l[a],l[a-1],Q[5+a],Q[5+a])}n([[1001,419,158],[1059,429,121],[1130,477,141],[1106,575,133],[1049,595,131],[1073,494,174]],[1103,490,173],[Q[5],Q[6],Q[5],Q[7],Q[6],Q[4]],34),n([[1005,316,106],[1084,301,89],[1156,466,154],[1132,455,149]],[1101,367,151],[Q[3],Q[6],Q[4],Q[5]],35),i.rod(t(1085,353,167),t(1014,373,176),18,14,Q[5]).rod(t(1062,553,166),t(1107,544,149),9,12,Q[4]),Zn(i,t,1089,354,167,23),Zn(i,t,1084,562,170,11),Zn(i,t,816,374,154,29,!0),Zn(i,t,902,428,176,16),Zn(i,t,1003,512,186,42);for(let[o,a,c,l,u]of[[679,403,28,69,12],[713,407,65,58,12],[756,418,89,51,13],[793,421,97,46,12],[831,430,104,39,11]])bs(i,t(o,a,c),t(o+15,a+l,c-.5),u,e>0?15054227:Q[4],!0)}function Wg(i,t,e){fi(i,[t(692,623,18),t(746,598,89),t(975,496,171),t(1013,534,161),t(839,597,126),t(752,657,53)],t(851,576,165),[Q[3],Q[3],Q[5],Q[6],Q[6],se[6]],e,27),i.quad(t(702,615,2),t(718,617,65),t(974,495,166),t(990,507,0),Q[6],Q[8]).tri(t(699,623,0),t(752,654,58),t(752,655,0),se[5]).quad(t(752,655),t(752,655,56),t(1005,539,126),t(1013,543),Q[8]);for(let[n,s,r,o]of[[708,618,25,61],[745,607,67,51],[782,587,94,47],[819,572,104,44],[856,555,122,39],[893,539,127,35]])bs(i,t(n,s,r),t(n-17,s-o,r-4),11,e>0?13872276:Q[4],!0);Zn(i,t,950,519,179,11)}function jc(i,t,e,n){let[s,r,o,a]=[[1098,437,154,1],[1234,437,127,.779],[1331,436,86,.536]][n],c=(h,d,p)=>t(s+a*h,r+a*d,o*p),l=[c(12,-132,0),c(41,-96,.56),c(71,12,.87),c(24,128,.6),c(0,139,0)],u=[c(183,-112,0),c(203,-71,.52),c(198,4,.72),c(167,82,.57),c(134,117,0)];for(let h=0;h<4;h++)i.quad(l[h],u[h],u[h+1],l[h+1],Q[6],Q[7]);i.rod(c(-6,4,0),c(251,-21,0),120*a,48*a,Q[8],9),fi(i,[c(69,-91,.64),c(176,-54,.61),c(137,101,.62),c(75,101,.73)],c(126,21,.968),[se[6],se[5],se[6],se[4]],e,14),fi(i,[c(-19,-155,.41),c(66,-148,.01),c(225,-108,.23),c(166,-61,.84),c(118,16,1.08),c(66,-51,.98)],c(124,-92,1.072),[Q[0],Q[1],Q[2],Q[4],Q[4],Q[3]],e,31),fi(i,[c(118,17,1.075),c(182,-71,.78),c(209,7,.762),c(164,74,.86),c(123,97,1.01)],c(171,16,1.069),[Q[5],Q[5],Q[7],Q[6],Q[6]],e,25),fi(i,[c(106,45,1.015),c(164,89,.98),c(123,126,.66),c(29,144,.46),c(52,111,.91)],c(88,126,.931),[Q[5],Q[6],Q[7],Q[7],Q[6]],e,27),i.tri(c(91,-4,.994),c(118,18,1.08),c(107,46,1.03),se[3],se[1],se[4]).tri(c(118,18,1.08),c(107,46,1.03),c(92,30,1.05),se[1],se[3],se[2]).tri(c(117,18,1.081),c(106,25,1.092),c(109,2,1.066),se[0],se[2],se[4])}function va(i,t,e,n,s,r,o){let[a,c,l]=n,[u,h,d]=s,[p,g,x]=r,m=Math.hypot(p-a,g-c),f=(g-c)/m*o,y=(a-p)/m*o;fi(i,[t(a-f,c-y,l),t(u-f*.75,h-y*.75,d),t(p,g,x),t(u+f*.58,h+y*.58,d),t(a+f,c+y,l)],t(u,h,d+.69*o),[Q[3],Q[2],Q[1],Q[2],Q[5]],e,o*.71,.081)}function Xg(i,t,e,n){if(n===4)for(let s=0;s<4;s++)va(i,t,e,[1135+46*s,276+s*12,32],[1222+39*s,202+25*s,36],[1421-31*s,112+52*s,11],23-s*2.7),Zn(i,t,1137+s*46,285+10*s,38,19-s*1.81);else if(n===5||n===6)for(let s=0;s<3;s++)va(i,t,e,[977+7*s,592-s*6,85],[1038+17*s,657-s*31,144],[1154-21*s,728-53*s,208],14);else if(n===10||n===11){for(let s=0;s<5;s++)va(i,t,e,[1218+s*12,546-s*7,143],[1299,648-31*s,222],[1434-15*s,706-50*s,262],17-s*.94);Zn(i,t,1215,551,168,24)}else if(n===9){for(let s=-4;s<=4;s++)va(i,t,e,[1508,402+7*s,29],[1571-3*Math.abs(s),403+32*s,32],[1664+4*s,406+45*s+.33*s**3,8],18);Zn(i,t,1503,401,42,37)}}function qg(i,t,e,n){let s=r=>t(902+r*48,428+r*91,179);n===2?i.rod(s(.02),s(.51),12,12,Q[4]).rod(s(.477),s(.567),14,14,Q[2]):i.rod(s(.29),s(1),7,8,Q[1]).rod(s(.86),s(.94),9,9,se[5])}function Du(i=!1){let t=new Ee,e=[];t.distant=i;let n=(r,o)=>{let a=t.positions.length/3;for(let c of[-1,1])o(t,(u,h,d=0)=>Xe(u,h,c*d),c,r);for(let c=a;c<t.positions.length/3;c++)e.push(r)};n(0,(r,o,a)=>{Gg(r,o,a),jc(r,o,a,0)}),n(1,Wg);for(let r of[2,3])n(r,qg);n(7,(r,o,a)=>jc(r,o,a,1)),n(8,(r,o,a)=>{jc(r,o,a,2),r.rod(o(1438,432),o(1507,400),46,16,Q[4]).rod(o(1446,429),o(1451,427),44,42,se[3])});for(let r of[4,5,6,9,10,11])n(r,(o,a,c,l)=>{(r===5||r===10)&&c<0||(r===6||r===11)&&c>0||Xg(o,a,c,l)});let s=t.geometry();return s.deleteAttribute("normal"),s.setAttribute("segment",new ce(e,1)),s.computeBoundingSphere(),s.boundingSphere.radius+=180,s}var pi=[[0,0,0],Vg,Xe(902,428),Xe(950,519),Xe(1138,285),Xe(981,584,85),Xe(981,584,-85),Xe(1227,447),Xe(1333,441),Hg,Xe(1215,551,162),Xe(1215,551,-162)].map(i=>ft(...i));function Yg(){let i=pi.map(()=>new jt),t=ft().subVectors(pi[3],pi[2]).normalize(),e=ft(),n=ft(),s=new ln;function r(a,c,l,u){let h=i[a];c==="x"&&h.makeRotationX(l),c==="y"&&h.makeRotationY(l),c==="z"&&h.makeRotationZ(l);let d=pi[a];e.copy(d).applyMatrix4(h).negate().add(d),h.setPosition(e),u&&h.premultiply(i[u])}function o(a){let c=.831*a+.213*Math.sin(.498*a),l=c+.135*De(c*2),u=nt(.52,.98,Qc(.561*a-2.385+.21*De(.31*a)));r(1,"z",.086*u-.03*Qc(.693*a)),n.copy(pi[3]).applyMatrix4(i[1]),e.subVectors(n,pi[2]).normalize(),s.setFromUnitVectors(t,e);for(let h of[2,3])i[h].makeRotationFromQuaternion(s),e.copy(pi[h]).applyQuaternion(s).negate().add(h===2?pi[2]:n),i[h].setPosition(e);r(4,"z",.045*De(.54*a)-.078*u),r(5,"x",.21*De(l-.95)),r(6,"x",-.17*De(l-1.21)),r(7,"y",.163*De(l-.7)),r(8,"y",.218*De(l-1.3),7),r(9,"y",.362*De(l-1.95),8),r(10,"x",.243*De(l-1.51),7),r(11,"x",-.22*De(l-1.32),7)}return{drive:o,joints:i}}var Zg=[[7.6,.747,.466,.528,.61,.298,.427,0],[-7.8,.877,.282,.801,.474,.067,.109,9.43],[-12.9,.907,.618,.228,.709,.038,.071,20.72]];function Uu(i,t,e){let n=Du(),s=Du(!0),r=Zg.map(([o,a,c,l,u,h,d,p],g)=>{let{drive:x,joints:m}=Yg(),f=xa(t,m),y=new Te(g===0?n:s,f);y.name=`Predatore meccanico ${g+1}`,i.add(y);let b=ft(...Xe(816,374,182)),v=ft(),S=[[0,ft(...Xe(1209,455,167))],[7,ft(...Xe(1326,453,137))],[8,ft(...Xe(1394,447,95))]],w,C,I;return{reframe(M){I=M.portrait,w=Re(M,7,o,a,c,l,u),C=Math.min(w.width,w.height*Tt(1.95,.602,M.portrait))*Tt(h,d,M.portrait)/1010,y.scale.setScalar(C)},update(M,_,E,R){let U=M-w.y;if(y.visible=E&&t.flooded.value>0&&Math.abs(U)<(27-o)*.73,!y.visible)return;let F=_*(1+g*.09)+p,O=.276*F+.06*De(.499*F),L=.4*De(.833*F),z=g?2.36:1;if(y.position.set(w.x-C*(67*z*De(O)+12*L),w.y+C*(24*De(.307*F)+14*De(.61*F)),w.z+C*98*Qc(O*.71)),R&&!R(y.position,C*812)){y.visible=!1;return}x(F),y.rotation.set(.087*De(O*.58),.238+.119*De(O+.15),.049*De(.475*F)-.033,"YXZ"),y.updateMatrixWorld();let N=U/(27-o),Y=(g?.61:1)*(1-nt(Tt(.26,.087,I),Tt(.64,.292,I),N))*t.flooded.value;f.uniforms.opacity.value=Y,f.uniforms.lamp.value=1+.025*De(1.436*F),v.copy(b).applyMatrix4(y.matrixWorld),e.light(v,238*C,[1,.26,.014],.458*Y),e.light(v,87*C,[1,.53,.012],.67*Y);for(let[j,Z]of S)v.copy(Z).applyMatrix4(m[j]).applyMatrix4(y.matrixWorld),e.light(v,138*C,[1,.25,.016],Y*(j===0?.34:.24))}}});return{reframe(o){for(let a of r)a.reframe(o)},update(o,a,c,l){for(let u of r)u.update(o,a,c,l)}}}var Vi=.312,_a=.219,ya=[Math.sin(Vi)*_a,-.093,-Math.cos(Vi)*_a];function Ma(i){let t=1-nt(1.13,1.63,i.aspect),e=Re(i,4,8.74,.726+.012*t,.474,.544,.586),s=Math.min(e.width,e.height*Tt(1.87,.59,i.portrait))*Tt(.287-.006*t,.447,i.portrait);return{...e,radius:s}}function ba(i){let t=i.portrait,e=Re(i,6,7.23,.771,.489,.595,.612),n=Math.min(e.width,e.height*Tt(1.877,.59,t))*Tt(.277,.422,t)/1370,s=Tt(.62,.351,t),r=Math.cos(s),o=Math.sin(s),a=112;return{anchor:e,scale:n,yaw:s,speed:a,x:r,z:o,dx:r*a*n,dz:-o*a*n}}var $n=class extends Ee{points=[];tri(t,e,n,...s){return this.points.push(t,e,n),super.tri(t,e,n,...s)}bind(t,e,n,s=2){let r=this.mesh(t,e,n);return r.geometry.deleteAttribute("normal"),r.geometry.boundingSphere=new hn(ft(),s),this.buffer=r.geometry.attributes.position,this.buffer.setUsage(Ne),this.positions=this.colors=null,r}update(){let t=this.buffer.array;for(let e=0,n=0;e<this.points.length;e++){let s=this.points[e];t[n++]=s[0],t[n++]=s[1],t[n++]=s[2]}this.buffer.needsUpdate=!0}};function Hi(i,t,e,n,s=ft(1,0,0)){let r=ft(),o=ft(),a=[],c=[];for(let l=0;l<e;l++)c.push([Math.cos(l*ie/e),Math.sin(l*ie/e)]);for(let l=0;l<=t;l++){let u=c.map(()=>[0,0,0]);l&&i.join(a[l-1],u,(h,d)=>n(l-1,h,d),(l&1)===1),a.push(u)}return function(u,h,d,p,g=p,x=0){o.crossVectors(d,s).normalize(),r.crossVectors(o,d).normalize();let m=Math.cos(x),f=Math.sin(x);for(let y=0;y<e;y++){let[b,v]=c[y],S=a[u][y],w=b*p*m-v*g*f,C=b*p*f+v*g*m;S[0]=h.x+w*r.x+C*o.x,S[1]=h.y+w*r.y+C*o.y,S[2]=h.z+w*r.z+C*o.z}}}var Sa=`
attribute vec3 pigment;
varying vec3 world,albedo;
void main(){
  albedo=pigment;
  world=(modelMatrix*vec4(position,1.)).xyz;
  gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;var{sin:fe,cos:en}=Math,$g=[[[1129,228,0],[1049,254,0],[992,272,0],[941,305,0],[955,336,0]],[[1196,237,0],[1135,239,99],[1050,272,96],[984,295,91],[995,328,94]],[[1323,214,0],[1251,235,139],[1161,296,197],[1106,327,165],[1109,365,136]],[[1467,185,0],[1379,208,166],[1329,330,241],[1215,407,215],[1215,446,169]],[[1590,203,0],[1586,272,191],[1488,452,259],[1386,586,213],[1336,597,151]],[[1694,252,0],[1756,327,149],[1694,492,218],[1617,654,161],[1511,756,0]],[[1841,318,0],[1868,359,101],[1859,487,144],[1812,596,90],[1737,677,0]],[[1989,358,0],[1979,409,72],[1970,467,86],[1948,536,68],[1919,582,0]],[[2098,384,0],[2087,411,39],[2091,459,57],[2071,496,45],[2077,529,0]]],ge=[9431807,4505065,2129861,1659801,2310788,1453667,1517398,1186114,1382713,725035,527651,396313],Gi=[6448553,4278147,4536188,3155808,2630997,1973834,1644597,658978],Jg=["01 22 13 54","12 34 45 64","24 55 96 76","35 66 78 87","34 66 77 98","55 76 89 98","56 67 88 99","55 67 88 99"],wa=[1384,637,0];function Kg(i,t){let e=(h,d,p=0)=>[h,-d,t*p],n=$g.map(h=>h.map(d=>e(...d)));for(let h=1;h<n.length;h++){let d=n[h-1],p=n[h];if(Jg[h-1].split(" ").forEach(([g,x],m)=>{let f=[d[m],p[m],p[m+1],d[m+1]];(h+m)%3===1&&f.push(f.shift());let y=m===3&&h<=4;i.quad(...f,y?Gi[h-1]:ge[g],y?Gi[h]:ge[x])}),h<=4){let g=e(1405,568,0);i.tri(d[4],p[4],g,198169)}}let s=e(1458,510,245);i.tri(e(1205,395,214),e(1394,588,224),s,Gi[3]).tri(s,e(1308,421,235),e(1205,395,214),Gi[2]).tri(s,e(1394,588,224),e(1392,670,197),ge[8]).tri(e(1392,670,197),e(1394,588,224),e(1336,597,151),ge[8]).quad(e(1336,597,151),e(1511,756),e(1364,715),e(1405,568),ge[10]);let r=e(1567,363,258);i.tri(r,e(1658,449,244),e(1542,669,205),ge[7]).tri(e(1596,593,230),e(1658,449,244),e(1542,669,205),ge[5]).tri(e(1395,635,215),e(1464,468,257),e(1542,669,205),ge[8]).tri(e(1542,669,205),e(1464,468,257),e(1618,403,239),ge[9]);let o=i.points.length,a=[e(1143,301,182),e(1218,257,194),e(1291,280,213),e(1273,342,229),e(1205,350,218)],c=e(1225,309,231);for(let h=0;h<5;h++)i.tri(a[h],a[(h+1)%5],c,ge[[5,4,6,6,8][h]]);i.ellipsoid(e(1221,307,216),[47,40,25],198940,9,4),i.ellipsoid(e(1214,307,234),[27,26,16],277891,8,4),i.ellipsoid(e(1209,304,245),[16,16,12],42472,7,4),i.ellipsoid(e(1201,298,252),[6,7,6],8715007,6,3),i.label(o,3);for(let h=0;h<7;h++){let d=1515+56*h,p=504-46*fe(.41*h),g=256-12*h-1.42*h*h,x=5-h*.43;i.ellipsoid(e(d,p,g),[x,x,x],h%2?1215683:1066368,5,3)}let l=i.points.length,u=[[958,322,22,121,39,12],[982,316,61,163,43,17],[1013,317,96,131,29,14],[1049,330,111,91,21,11],[1083,342,139,145,23,17],[1124,361,148,88,21,11],[1152,384,156,111,14,14],[1182,404,166,99,9,11],[1217,436,169,94,5,12],[1246,467,172,78,-4,11],[1271,501,174,55,-7,11]];for(let[h,d,p,g,x,m]of u)bs(i,e(h,d,p),e(h-x-.146*g,d+g*(h>1060?.91:1),p*.969),m,Ae(10930409,(t<0?.29:1)*(.95-.00169*(h-943))));i.label(l,2)}function jg(i,t){let e=i.points.length,n=(a,c,l=0)=>[a-wa[0],wa[1]-c,t*l],s=[[[809,708,0],[784,758,0],[874,844,0],[1236,695,0]],[[838,691,77],[835,736,102],[945,814,85],[1244,679,97]],[[971,679,136],[954,718,158],[1081,784,154],[1296,674,152]],[[1134,628,166],[1158,679,194],[1207,739,149],[1330,663,182]],[[1340,581,158],[1384,621,212],[1393,686,189],[1442,602,165]]].map(a=>a.map(c=>n(...c)));for(let a=1;a<s.length;a++){let c=s[a-1],l=s[a];i.quad(c[0],l[0],l[1],c[1],a<3?ge[3]:Gi[1],Gi[2]).quad(c[1],l[1],l[2],c[2],Gi[4],ge[7]).quad(c[2],l[2],l[3],c[3],ge[9],ge[8]).tri(c[0],l[0],n(1401,628,0),395549).tri(c[3],l[3],n(1401,628,0),ge[9])}i.quad(...s.at(-1),ge[8]),i.label(e,1);let r=i.points.length,o=[[817,717,22,169,14,17],[846,707,61,223,21,19],[882,708,96,117,6,12],[926,698,130,185,15,19],[961,687,141,108,5,13],[999,682,147,156,11,17],[1041,662,147,117,-2,14],[1088,651,154,145,3,17],[1132,642,161,87,-8,13],[1171,628,162,94,-11,15],[1206,626,158,78,-7,13],[1241,624,162,83,-5,15],[1281,612,156,69,-4,13]];for(let[a,c,l,u,h,d]of o)bs(i,n(a,c,l),n(a-h-.093*u,c-u*(a>900?.893:.973),l*.941),d,Ae(10730207,(t<0?.26:1)*(.9-.00116*(a-817))));i.label(r,2)}function Qg(i){for(let[t,e,n,s]of[[1334,226,141,76],[1414,211,209,171],[1527,217,206,214],[1633,259,173,198],[1711,299,132,215],[1815,337,116,169],[1924,379,102,148]]){let r=[t+s,n-e,0],o=[t+s*.44,n*.63-e,0];for(let a of[-1,1]){let c=[t,-e-24,a*19],l=[t+98,-e-43,a*12],u=[t+s*.44+27,n*.61-e,7*a];i.tri(c,o,u,ge[4]).tri(o,u,r,ge[3]).tri(c,l,u,ge[7]).tri(u,l,r,ge[8]).tri(r,l,[t+143,-e+48,0],ge[9])}}}function t1(i,t){let e=[1537,-565,222*t],n=[1584,-621,176*t],s;for(let[c,l,u]of[[1847,-371,302],[1943,-465,341],[1955,-578,366],[1927,-714,369],[1871,-831,307],[1736,-867,218]]){let h=[c,l,u*t],d=[(c+1537)*.5,(l-565)*.5,(u+261)*.5*t];i.tri(e,d,h,ge[5]).tri(d,n,h,ge[7]),s&&i.tri(n,s,h,ge[9]),s=h}let r=[2069,-454,0],o=[[2326,-212,0],[2305,-384,24],[2261,-459,36],[2299,-543,19],[2296,-699,7]],a;for(let c=0;c<o.length;c++){let[l,u,h]=o[c],d=[l,u,h*t],p=c<=2?[2098,-384,0]:[2077,-529,0];a&&i.tri(r,a,d,ge[8]).tri(p,a,d,ge[6]),a=d}}var Ss=class extends $n{tags=[];label(t,e){this.tags.push([t,this.points.length,e])}bind(...t){let e=new Float32Array(this.points.length);for(let[s,r,o]of this.tags)e.fill(o,s,r);let n=super.bind(...t);return n.geometry.setAttribute("tissue",new ce(e,1)),n}};function e1(i){return new Jt({uniforms:{...i,beacon:{value:ft()},sight:{value:ft()},cranium:{value:ft()},span:{value:1},arrival:{value:1},departure:{value:1}},side:de,vertexShader:Sa.replace("attribute vec3 pigment;","attribute vec3 pigment; attribute float tissue; varying float part;").replace("albedo=pigment","part=tissue; albedo=pigment"),fragmentShader:`
      ${Ln}
      uniform vec3 beacon,sight,cranium;
      uniform float span,arrival,departure;
      varying vec3 world,albedo;
      varying float part;
      void main(){
        vec3 eye=cameraPosition-world;
        vec3 v=normalize(eye);
        vec3 n=normalize(cross(dFdx(world),dFdy(world)));
        vec3 L=(beacon-world)/span;
        float range=max(.003,length(L));
        vec3 l=L/range;
        vec3 water=column(screenUV());
        // The small faceted esca is the only luminous material. All other
        // highlights follow it, including the reflection on the eye.
        if(part>4.5){
          float facets=.51+.48*max(0.,dot(v,n));
          vec3 gem=albedo*(.62+facets*.59)+vec3(.39,.115,.096)*pow(abs(n.y),3.);
          gl_FragColor=vec4(water+gem*emission.y,1.);
          return;
        }
        // Soft self-shadow. Closest approach of the lamp-to-surface
        // segment to the volume of the skull, in units of head length.
        vec3 toSkull=(cranium-world)/span;
        float t=clamp(dot(toSkull,l),0.,range);
        float occlusion=(1.-smoothstep(.24,.428,length(toSkull-t*l)))*smoothstep(.0,.239,t);
        float key=clamp(dot(n,l)*.73+.34,0.,1.);
        float spec=pow(max(0.,dot(n,normalize(l+v))),15.);
        float rim=pow(1.-clamp(dot(n,v),0.,1.),2.);
        float falloff=1./(1.+.977*range*range);
        float flux=falloff*(1.-occlusion*.683);
        vec3 brine=vec3(.046,.606,.961);
        vec3 c=albedo*(.624+.81*key);
        c+=brine*(.27*key+.52*spec+.17*rim)*(.06+albedo.b);
        // Returning light has a longer path and a lower albedo on scales
        // than on enamel. The nearest crowns become legible first.
        float lit=smoothstep(.367+.151*range,1.027,arrival);
        if(part>1.5 && part<2.5){
          float front=min(.781,-.123+.956*range);
          lit=smoothstep(front,min(.99,front+.318),arrival);
          c=albedo*(.642+.65*key)+vec3(.25,.68,.85)*(.27*spec+.084*rim);
          flux=falloff*(1.14-occlusion*.66);
        }else if(part>2.5 && part<3.5){
          lit=smoothstep(.474,.941,arrival);
          float iris=length(sight-world)/span;
          c+=vec3(.066,.291,.569)*exp(-25.*iris)+albedo*.25;
          flux=falloff*1.17;
        }else if(part>3.5){
          lit=smoothstep(.19+.28*range,.975,arrival);
          // The filament has no emission. Only a narrow edge on its
          // inner curve faces the bulb. The socket returns very little.
          float inner=max(dot(n,l),0.);
          c=albedo*(.432+.896*inner)+brine*(.315*spec+.276*rim)*inner;
          c+=brine*(.21+.068*rim)*(1.-smoothstep(.0,.424,range));
          flux*=mix(.829,.271,smoothstep(.061,.727,range));
        }else if(part>.5){
          lit=smoothstep(.25+.188*range,.945,arrival);
          flux=falloff*1.073;
          c+=brine*key*.035;
        }
        float T=exp(-.047*max(0.,length(eye)-17.));
        float scatter=.27*albedo.b*(1.-smoothstep(.23,1.51,range));
        if(part>3.5)scatter*=.395;
        c=c*flux*1.14+brine*scatter;
        c*=lit*pow(departure,.72+.69*range)*T;
        gl_FragColor=vec4(water+c,1.);
      }
    `})}function n1(i){let e=Hi(i,18,7,(r,o,a)=>Ae(ge[r<5?4:r<10?3:2],.79+.145*a+.067*(o%3)),ft(0,0,1)),n=ft(),s=ft();return function(o,a){n.set(1186,-269,0);for(let c=0;c<=18;c++){let l=c/18,u=.232+l*2.916-.055*fe(5.28*l),h=o-1.42*l,d=l*(.123*fe(.88*h)+.047*en(.68*h)+.09*fe(1.48*h));s.set(-fe(u+d),en(u+d),(-.11+.088*fe(.52*h))*l).normalize(),c&&n.addScaledVector(s,697/18),e(c,n,s,6.101+20.3*(1-l)**1.73)}a.position.copy(n)}}function Fu(i,t,e){let n=zi(i,"Melanoceto"),s=zi(n,"Testa e tronco"),r=e1(t),o=new Ss,a=new Ss,c=new Ss,l=new Ss;for(let M of[-1,1])Kg(o,M),jg(a,M),t1(o,M);Qg(o);let u=ft(),h=n1(l),d=o.bind(s,r,"Scheletro e pinne",2800),p=a.bind(s,r,"Mandibola",950);p.position.set(wa[0],-wa[1],0),l.label(0,4),l.bind(s,r,"Illicio",1600);let g=(M,_)=>Array.from({length:5},(E,R)=>{let U=ie*(R+_)/5;return[32*en(U),M,32*fe(U)]}),x=g(15,0),m=g(-13,.51);for(let M=0;M<5;M++){let _=(M+1)%5;c.tri(x[M],x[_],[0,38,0],M%2?2412031:7667711).tri(x[M],m[M],x[_],M===0?12713983:7203327).tri(m[M],m[_],x[_],47324).tri(m[M],m[_],[0,-36,0],M%2?6615039:50657)}c.label(0,5);let f=c.bind(s,r,"Esca",46);s.position.set(-1384,485,0);let y=d.geometry.attributes.position.array.slice(),b=r.uniforms,v,S,w,C,I;return{reframe(M){C=M.portrait,v=ba(M),S=v.anchor,I=Math.min(Tt(.612,.155,C),.362*(M.y[6]-M.y[7])/S.height),w=v.scale,b.span.value=w*635,n.scale.setScalar(w)},update(M,_,E){if(n.visible=E&&Math.abs(S.y-M)<21,!n.visible)return;let R=.203*_+.312*fe(.135*_),U=.441*_-.13*fe(.711*_),F=136*fe(R)+37*fe(U),O=136*en(R)*(.203+.04212*en(.135*_))+37*en(U)*(.441-.09243*en(.711*_)),L=.179*_,z=.296*_,N=81*fe(L)**3+26*fe(z)**2,Y=43.497*fe(L)**2*en(L)+15.392*fe(z)*en(z),j=v.speed+O,Z=_*1.377+.00435*F+.26*en(.32*_),lt=nt(62,157,j),At=fe(1.19*_+.157*fe(_*.4)),Ot=26*fe(.28*_)+10*fe(.565*_),St=Math.atan2(7.28*en(.28*_)+5.65*en(.565*_),Math.hypot(j,Y)),q=v.yaw+Math.atan2(Y,j);n.position.set(S.x+w*(-v.x*F+v.z*N),S.y+w*Ot,S.z+w*(v.z*F+v.x*N));let $=.054*fe(2*L)+.035*fe(.317*_)-.022*fe(Z-.2);n.rotation.set($,q,-St,"YZX");let at=nt(.63,.99,en(.551*_-2.27+.413*fe(R)+.21*fe(.096*_)));p.rotation.z=.024*At+.101*at+.037;let ht=o.buffer.array;for(let Wt=0;Wt<ht.length;Wt+=3){let Ut=y[Wt],Ft=y[Wt+1],gt=y[Wt+2],ne=nt(1460,2410,Ut),yt=(.56+.44*lt)*ne*fe(Z-(Ut-1490)*.0046),Vt=nt(214,336,Math.abs(gt))*nt(1460,1826,Ut),ve=1+.026*At*nt(1100,1380,Ut)*(1-ne),oe=Z-.0048*Math.max(0,Ut-1590)+$*Math.sign(gt)*3.21;ht[Wt]=Ut-26*yt*yt-26*Vt*fe(oe),ht[Wt+1]=Ft+35*Vt*fe(oe-.7)+ne*17*fe(R*2.16)-14*(ve-1),ht[Wt+2]=gt*ve+189*yt+Vt*Math.sign(gt)*39*en(oe-.56)}o.buffer.needsUpdate=!0,h(_,f),f.rotation.y=_*.326,l.update(),n.updateMatrixWorld(),u.set(0,0,0).applyMatrix4(f.matrixWorld),b.beacon.value.copy(u),b.sight.value.set(1200,-302,254).applyMatrix4(s.matrixWorld),b.cranium.value.set(1398,-398,0).applyMatrix4(s.matrixWorld);let dt=(M-S.y)/S.height;b.arrival.value=1-nt(.034,.431,dt),b.departure.value=1-nt(Tt(.146,.016,C),Math.min(I,.537),-dt);let Pt=.948+.043*At,te=1-nt(Tt(.269,.023,C),I,-dt),D=(1-nt(.522,.707,dt))*te*Pt;t.lureLight.value.set(u.x,u.y,u.z,w*374),t.emission.value.y=D,u.z+=w*37,e.light(u,w*381,[.012,.648,.97],.37*D),e.light(u,w*121,[.36,.87,.96],.36*D)}}}var{sin:Ue,cos:mi}=Math,i1=[2681854,906221,105415,91802,17273,20600],s1=[14352365,9109466,6356935,2881464,1107122,703153,367784,226183,21367],r1=[12515583,7337215,2222847,642815,505343,433894,293580,86944,406906];function o1(i,t,e){let n=i/t+e+.037*Ue(i*.521+e*9),s=n-Math.floor(n),r=nt(.015,.307,s)*(1-nt(.307,.913,s)),o=nt(.043,.509,s);return{contraction:r,lift:.475*(o-s),cycle:n}}function a1(i,t,e){let s=[[.006,.81],[.335,.764],[.624,.644],[.844,.472],[.97,.241],[1,.059],[.983,.008],[.955,.021],[.898,.123],[.579,.244],[.01,.285]].map(([o,a],c)=>Array.from({length:t},(l,u)=>{let h=(u+(c%2?.33:0)*(c>=5&&c<=8?0:1)+.09*(e()-.5))*ie/t,d=o*(.991+.018*e()),p=a+(.5+.5*mi(h*8))*(c>=4&&c<=8?.047:.006)+.036*(e()-.5);return{p:[0,0,0],x:mi(h)*d,z:Ue(h)*d,h:p}})),r=[0,1,1,2,3,1,0,2,4,5];for(let o=1;o<s.length;o++){let a=s[o-1].map(l=>l.p),c=s[o].map(l=>l.p);i.join(a,c,()=>{let l=r[o-1];return o===7?8060921:Ae(i1[l],.74+e()*.45)},o%2)}return function(a){for(let c=0;c<s.length;c++){let l=1-a*(.094+.122*nt(1,6,c)),u=.119*a*nt(3,6,c);for(let{p:h,x:d,z:p,h:g}of s[c])h[0]=l*d,h[1]=g*(1+.082*a)-u,h[2]=l*p}return s[6]}}function c1(i,t,e,n){let s,r=[.01,.452,.617,.518,.319,.008],o=[.405,.314,.16,.052,.044,.152],a=[5,4,3,2,2],c=[];for(let l=0;l<r.length;l++){let u=[];for(let h=0;h<t;h++){let d=ie*(h+(l%2?.22:0))/t,p=r[l]*mi(d),g=r[l]*Ue(d),x=o[l]-(l===3&&h%2?.185:0),m=[p,x,g];u.push(m),c.push({p:m,x:p,h:x,z:g})}l&&i.join(s,u,()=>e[a[l-1]+Math.floor(3*n())-1],l%2),s=u}return function(u){for(let{p:h,x:d,h:p,z:g}of c)h[0]=d*(1-.18*u),h[1]=p*(1+.18*u)-u*.076,h[2]=g*(1-.18*u)}}function l1(i,t){let e=[0,0,0],n=[0,0,0],s=[],r=Array.from({length:5},(l,u)=>{let h=[0,0,0],d=u*ie/5;return s.push([h,mi(d)*.028,Ue(d)*.028]),h});for(let l=0;l<5;l++)i.tri(e,r[l],r[(l+1)%5],l%2?8191999:1501695).tri(n,r[(l+1)%5],r[l],l%2?1766655:636655);let o=Hi(i,1,3,()=>2286072),a=ft(),c=ft(0,-1,0);return function(u,h,d,p,g,x){a.set(...u[t].p),o(0,a,c,.009),a.x+=.027*Ue(.91*h+t),a.y-=.104,o(1,a,c,.007),e[0]=n[0]=a.x,e[2]=n[2]=a.z,e[1]=a.y,a.y-=.044,n[1]=a.y-.038;for(let[m,f,y]of s)m[0]=a.x+f,m[1]=a.y,m[2]=a.z+y;a.applyMatrix4(d),a.z+=.029*p,g.light(a,.206*p,[0,.73,1],x*.75)}}function h1(i,t,e,n,s){let r=[],o=t?10:6,a=ft(),c=ft();for(let l=0;l<o;l++){let u=l<(t?3:2),h=t?u?17:23:10,d=u?l*ie/(t?3:2)+.54:t?[0,1.067,1.598,2.124,3.163,4.216,5.237][l-3]:(l-2)*ie/4-.248,p=u?.123+s()*.043:.012+s()*.011,g=u?.314:.835,x=s()*ie,m=(2.056+s()*.841+(u?.53:0))*(e?.84:.99),f=Hi(i,h,u?4:3,(y,b,v)=>{let S=u?Math.floor(1.21+1.44*y/h+s()*1.23+.46*(b%2)):5,w=1-(y/h)**2*.482;return Ae(n[S],w*(.901-.087*(b%2)+.08*v))});r.push({angle:d,delay:x,width:p,r:g,n:h,link:f,length:m,ribbon:u})}return function(u,h,d,p){for(let{angle:g,delay:x,width:m,r:f,n:y,link:b,length:v,ribbon:S}of r){let w=mi(g),C=Ue(g),I=f*(1-.208*d);c.set(w*I,(S?.05:.133)-d*.115,C*I);for(let M=0;M<=y;M++){let _=M/y,E=_*v,R=u-.73*E,U=.56*R+x-E*2.52,F=Ue(h*ie-3.63*E-.4),O=nt(0,1.3,E),L=.208*Ue(.94*R-2.85*E)+.219*F+.182*Ue(U),z=(S?.081:.13)+O*.069+.146*Ue(2.84*E-.73*R+g);a.set(p*(.118+.361*O)+L+w*z,-1-.132*F,.2*Ue(.78*R-2.15*E)+C*z+.113*mi(U)).normalize(),M&&c.addScaledVector(a,v/y);let N=m*(.85+.22*mi(U+g))*(1-_**2.5)*(.71+.31*(1-_))*(1+(S?.213:.411)*nt(0,.63,_));b(M,c,a,N,S?N*.392:N,1.436*E+.82*Ue(R*.762-E*2)+g)}}}}function Nu(i,t,e){return new Jt({uniforms:{...i,energy:{value:1},pulse:{value:0}},defines:{...t?{CAP:1}:{},...e?{COLD:1}:{}},transparent:!0,depthWrite:!t,side:de,forceSinglePass:!t,vertexShader:Sa.replace("varying vec3 world","varying vec3 local,view; varying vec3 world").replace("albedo=pigment","local=position; albedo=pigment").replace("gl_Position=","view=(cameraPosition-world)*mat3(modelMatrix); gl_Position="),fragmentShader:`
      ${Yn}
      uniform float energy,pulse;
      varying vec3 world,albedo,local,view;
      void main(){
        vec3 eye=cameraPosition-world,v=normalize(view);
        vec3 n=normalize(cross(dFdx(local),dFdy(local)));
        float fresnel=pow(1.-clamp(dot(n,v),0.,1.),1.88);
        // A pulsating source within the bell. A warm core shines through
        // the creases and the ridges of the outer shell guide cyan light.
        vec3 d=local-vec3(-.09,.22-pulse*.071,.02);
        vec3 ray=normalize(d);
        float inside=exp(-2.72*dot(d,d));
        float transmission=abs(dot(n,ray));
        float key=clamp(dot(-ray,n)*.65+.35,0.,1.);
        float spec=pow(max(0.,dot(n,normalize(v-ray))),14.);
        vec3 light=vec3(.38,1.,.823),c;
        #ifdef COLD
          light=vec3(.045,.76,1.);
        #endif
        float alpha;
        #ifdef CAP
          float lip=1.-smoothstep(.0,.2,abs(local.y+pulse*.11));
          float transparency=.48+.409*fresnel+.156*transmission+.082*lip;
          float guiding=pow(1.-min(1.,transmission),1.375);
          c=albedo*(.316+.797*fresnel+.734*guiding);
          c+=vec3(.019,.334,.512)*fresnel+vec3(.056,.335,.329)*guiding;
          c+=light*(.123*lip+inside*(.821+.29*transmission));
          alpha=transparency*(gl_FrontFacing?1.:.66);
        #else
          float through=exp(-.267*length(d));
          float front=smoothstep(-.4,.614,local.z);
          c=albedo*(.699+.47*key)*(.68+.415*front+.24*through);
          c+=light*(inside*.34+(.146*key+.094*fresnel)*through);
          c+=vec3(.436,.43,.433)*spec*through;
          alpha=.932-.27*smoothstep(1.18,2.7,-local.y);
        #endif
        c*=energy;
        // A soft shoulder preserves the cut of the facets under a
        // contracted bell, where the flux density is highest.
        c=min(c,.651)+.39*(1.-exp(-2.61*max(vec3(0.),c-.651)));
        vec3 fog=fogColor(-cameraPosition.y);
        float T=exp(-.034*max(0.,length(eye)-18.));
        alpha*=(.22+.78*T)*smoothstep(0.,.32,energy);
        gl_FragColor=vec4(mix(fog,c,T),alpha);
      }
    `})}function u1({aspect:i,height:t,inset:e,bottomInset:n}){let s=.418+Math.max(0,Math.min(.077,(682+1.86*e-t)*4e-4)),r=Math.min(.805,.864-45/t)-Math.max(0,(56+n)/t-.123),o=Math.max(.15,Math.min(.591,i,(r-.554)/.46,(r-s)/.65));return{span:o,v:Math.min(.591,r-.46*o)}}var d1=[[4,4.1,.846,.783,.912,.765,.043,.081,3.98,.92],[4,-7.3,.926,.65,.133,.508,.023,.073,4.23,.56],[4,-15.4,.898,.832,.111,.87,.018,.042,3.82,.48],[5,7.5,.752,.359,.588,.591,.181,.277,4.81,1],[5,-4.5,.572,.494,.242,.58,.051,.139,4.29,.73],[5,-1.5,.882,.238,.825,.52,.039,.096,5.08,.71],[5,-16.2,.624,.684,.144,.748,.035,.067,3.89,.52],[4,-5.8,.698,1.016,.587,.955,.039,.096,4.14,.86],[4,4.3,.77,1.317,.749,1.185,.021,.047,3.71,.66]];function Ou(i,t,e,n){let s=We(n+407),r=d1.map(([o,a,c,l,u,h,d,p,g,x],m)=>{let f=m===3||m===0,y=m!==3,b=y?r1:s1,v=zi(i,`Medusa ${m+1}`);v.renderOrder=-34+a;let S=new $n,w=new $n,C=f?16:10,I=a1(S,C,s),M=c1(w,C,b,s),_=h1(w,f,y,b,s),E=y?[]:[0,3,6,9,12,14].map(Z=>l1(w,Z)),R=Nu(t,!0,y),U=Nu(t,!1,y);S.bind(v,R,"Campana",1.55).renderOrder=2,w.bind(v,U,"Gonadi e filamenti",4.2).renderOrder=1;let F=m===3?.91:s(),O=ft(),L,z,N,Y,j;return{reframe(Z){N=Tt(o===4?-.85:1,m===3?-.79:m%2?.42:-.62,Z.portrait),Y=Z.y[5],j=Z.portrait;let lt=j&&m===3?u1(Z):null;L=Re(Z,o,a,c,l,u,lt?.v??h);let At=lt?.span??Math.min(Z.aspect,j?.591:1.965);z=L.height*At*Tt(d,p,j)/2,v.scale.setScalar(z)},update(Z,lt,At){let Ot=(L.y-Z)/(27-a),St=(1-nt(Tt(.28,.023,j),Tt(.61,.191,j),Ot))*(1-nt(5.46,11.31,Y-Z));if(v.visible=At&&St>0&&Math.abs(Z-L.y)<(27-a)*.64+z*3.86,!v.visible)return;let{cycle:q,contraction:$,lift:at}=o1(lt,g,F),ht=lt*(.196+F*.08)+F*4.68,dt=Ue(ht*.78+.6)*.19+Ue(ht)*.11;v.position.set(L.x+z*(.32*Ue(ht)+.11*Ue(lt*.463+F)),L.y+z*(at-.104+dt),L.z+z*.22*mi(ht)),v.rotation.set(-.136+.091*Ue(ht-.51),.135*Ue(ht*.74),.251*N+.071*Ue(ht*1.41)),v.updateMatrixWorld();let Pt=x*(.971+.134*$)*St;for(let Wt of[R,U])Wt.uniforms.energy.value=Pt,Wt.uniforms.pulse.value=$;let te=I($);M($),_(lt+F*6,q,$,N);for(let Wt of E)Wt(te,lt,v.matrixWorld,z,e,Pt);w.update(),S.update(),O.set(-.09,.22-$*.071,.02).applyMatrix4(v.matrixWorld),y||(t.bellLight.value.set(O.x,O.y,O.z,z*1.117),t.emission.value.x=Pt*(.81+.431*$)),O.z+=z*1.06;let D=Pt*Pt*(f?1:.52);e.light(O,z*2.37,y?[.018,.506,1]:[.015,.96,.784],D*.184),e.light(O,z*.95,y?[.04,.79,1]:[.292,.94,.675],D*.233)}}});return{reframe(o){for(let a of r)a.reframe(o)},update(o,a,c){for(let l of r)l.update(o,a,c)}}}var{sin:fn,cos:tl,PI:f1}=Math;function dn(i,t,e,n,s=n){for(let r=1;r<t.length;r++){let o=t[r-1],a=t[r],c=e[r],l=e[r-1];o===l?i.tri(o,a,c,n):a===c?i.tri(o,a,l,s):r%2?i.quad(o,a,c,l,n,s):i.quad(a,c,l,o,s,n)}}function ur(i,t,e,n,s=n){for(let r=1;r<e.length;r++)i.tri(t,e[r-1],e[r],r%3?n:s)}function p1(i,t,e,n,s){let r=[],o=[],a=[],c=[0,.214,.552,.829,1];function l(S,w){return t(S,-.128+.056*(S/.186)**1.66+.114*(w-.112)**2,w)}let u=c.map(S=>l(.063+.11*S,.309-.013*S)),h=c.map(S=>l(.069+.094*S,-.098+.019*S)),d=t(0,-.116,.312),p=t(0,-.131,.125),g=t(0,-.118,-.103);ur(i,n[1],[n[0],d,...u,e[7]],9682406,8957919);let x=u;r.push(d,u[0]),o.push(e[7],u.at(-1));let m=[10535136,11323365,11192294,12047087,11389677];for(let S=0;S<5;S++){let w=[],C=[],I=[],M=m[S];for(let _ of c){let E=.056+.0034*S+_*(.118-.0073*S),R=Math.sin(f1*_),U=.246-.0586*S+(.038-.015*S)*_-.014*R,F=l(E,U),O=(j,Z)=>t(E,F[1]+j*R,U+Z*R),L=_===0||_===1,z=L?F:O(-.0074,.009),N=L?F:O(.0096,-.003),Y=L?F:O(-6e-4,-.0103);w.push(z),C.push(N),I.push(Y),L||a.push({top:z,foot:Y,i:S,u:_,h:z[1],z:z[2],low:Y[2],curve:R})}dn(i,x,w,M,Ae(M,1.04)),dn(i,w,C,2379145,2707078),dn(i,C,I,4681640,5011884),x=I,r.push(w[0]),o.push(w.at(-1))}dn(i,x,h,9550815,9681119),r.push(h[0],g),o.push(h.at(-1),e[5]),ur(i,p,r,12638701,12506606),ur(i,e[6],o,9877212,9286102);let f=t(0,-.088,-.292),y=t(.101,-.06,-.207),b=t(.148,-.031,-.305),v=t(.05,-.042,-.408);return ur(i,y,[g,...h,e[5]],10340073,9879016),i.tri(f,y,g,12113133).quad(y,e[5],e[4],b,7248847,3696553).quad(b,y,f,v,9088990,9155295).tri(b,s[1],e[4],2576782).tri(s[1],b,v,5735099).tri(s[0],v,f,6590148).tri(s[0],s[1],v,3303071),function(w,C){for(let{top:I,foot:M,i:_,u:E,h:R,z:U,low:F,curve:O}of a){let L=fn(1.69*w+.248*fn(C)-.13*_-.37*E)*O;I[1]=R-.0024*L,I[2]=U+.0039*L,M[2]=F-.0013*L}}}function m1(i,t,e,n){let s=[t(0,.039,.461),t(.093,.041,.457),e[0]],r=[t(0,.071,.392),t(.101,.091,.389),e[1]],o=[t(0,.119,.149),t(.102,.132,.231),e[2]],a=[t(0,.079,-.228),t(.105,.077,-.148),e[3]];dn(i,s,r,1465518,1332132),dn(i,r,o,2254015,475548),dn(i,o,a,1134746,536690),dn(i,a,n,203862,469096);let c=[t(0,.027,.454),t(.104,.025,.449),e[0]],l=[t(0,.005,.361),t(.092,.002,.369),t(.157,.004,.381)],u=[t(0,-.037,.475),t(.094,-.033,.459),e[8]],h=[t(0,-.056,.462),t(.101,-.049,.452),e[8]],d=[t(0,-.092,.381),t(.112,-.071,.366),e[7]];dn(i,s,c,534360,7498),dn(i,c,l,68393,135991),dn(i,l,u,267323,401498),i.tri(e[0],e[8],l[2],134706),dn(i,u,h,5406382,4090786),dn(i,h,d,7510992,7905235);let p=p1(i,t,e,d,n),g=[u[0],u[1],h[0],h[1]].map(x=>({v:x,y:x[1],z:x[2]}));return function(m,f){let y=.0058*fn(1.69*m+.248*fn(f)+.81)+.0035*fn(m*.71);for(let{v:b,y:v,z:S}of g){let w=y*(1-2.9*Math.abs(b[0]));b[1]=v-w,b[2]=S+w*.52}p(m,f)}}function g1(i,t){let e=[[.166,.005,.373,.057,.063,-.32],[.174,-.016,.428,.059,.049,-.27],[.181,-.048,.484,.054,.042,-.13],[.183,-.088,.528,.046,.039,.13],[.182,-.132,.55,.037,.036,.51],[.179,-.166,.549,.032,.031,.78],[.172,-.199,.529,.022,.023,1.04],[.158,-.219,.496,.014,.017,1.21],[.126,-.229,.444,.006,.008,1.31],[.111,-.221,.408,.001,.002,1.37]],n=[[-.94,.09],[-.61,.8],[.08,.94],[.783,.45],[.95,-.16],[.5,-.88],[-.24,-.9],[-.873,-.51],[-.153,-.36],[.21,.04],[-.17,.423]],s=[15268351,11064831,6789592,2185125,1327244,1062534,8565992,1919884,399173,1060964,4360408],r=e.map(()=>n.map(()=>[0,0,0]));for(let a=1;a<r.length;a++)i.join(r[a-1],r[a],(c,l)=>{let u=.97+.1*fn(a*1.526+c*2.489+l*3.1);return Ae(s[c],u)},a%2);for(let a of[0,e.length-1]){let c=r[a];ur(i,c[9],[c[8],c[5],c[4],c[3],c[2],c[10]],2314392),i.tri(c[10],c[1],c[2],3571426),i.tri(c[5],c[6],c[8],1324914).tri(c[7],c[6],c[8],1062517).tri(c[10],c[1],c[0],8965375)}let o=e.map((a,c)=>{let l=e[Math.max(0,c-1)],u=e[Math.min(c+1,e.length-1)],h=u[1]-l[1],d=u[2]-l[2],p=Math.hypot(h,d);return[d/p,-h/p]});return function(c,l){for(let u=0;u<r.length;u++){let h=u/(e.length-1),d=l-1.42*h+t*.17,[p,g,x,m,f,y]=e[u],b=.032*fn(.67*c+t*.76)+.111*tl(d),v=y+b*h,S=fn(v),w=tl(v),C=.018*fn(d-.72)+.009*tl(c*.46-h+.457*t),[I,M]=o[u];for(let _=0;_<n.length;_++){let[E,R]=n[_],U=(E*w-R*S)*m,F=(E*S+R*w)*f,O=r[u][_];O[0]=t*(p+U+C*h*h+.006*fn(.43*c+d)*h),O[1]=g+I*F+h*h*(b*.093-.011*fn(d)),O[2]=x+M*F+h*(.016*fn(d-.23)+.006*fn(.28*c+t))}}}}function x1(i,t,e){let n=t(.207,.106,.337),s=t(.104,.09,.378),r=t(.216,.042,.359),o=t(.266,.018,.304),a=t(.201,-.033,.362),c=t(.339,.024,.232);i.quad(n,s,t(.153,.051,.424),r,3312858,1994694).quad(n,r,o,c,866946,1130644).tri(n,c,t(.284,.071,.241),611263).tri(r,o,a,468064).tri(c,o,a,535404).tri(a,t(.153,.051,.424),r,270947).tri(n,s,t(.137,.121,.212),5613544).tri(n,t(.284,.071,.241),t(.137,.121,.212),2718680).tri(n,t(.263,.078,.297),t(.234,.068,.321),275058),i.ellipsoid(t(.208,.045,.346),[.036,.039,.041],469345,10,5),i.ellipsoid(t(.221,.047,.367),[.025,.027,.021],134444,10,5),i.ellipsoid(t(.231,.05,.38),[.011,.012,.008],e>0?1138331:669549,8,4),i.ellipsoid(t(.234,.052,.384),[.007,.008,.006],70963,8,4),i.ellipsoid(t(.232,.058,.387),[.0041,.004,.004],e>0?12582911:4620717,6,3)}function Bu(i,t,e){let n=(l,u,h)=>[l*e,u,h],s=[n(0,.002,-.513),n(.09,-.004,-.431),t[4]],r=m1(i,n,t,s),o=i.points.length,a=g1(i,e),c=i.points.length;return x1(i,n,e),i.tri(n(0,.025,-.252),n(0,.131,-.366),n(.02,.016,-.429),1265041).tri(n(.02,.016,-.429),n(0,.131,-.366),n(0,.016,-.499),735099).tri(n(0,.016,-.499),n(.02,.016,-.429),n(0,.025,-.252),999551),i.ellipsoid(n(.034,-.01,-.454),[.047,.023,.052],1263244,7,3),{roll:o,socket:c,animate(l,u){r(l,u),a(l,u)}}}function zu(i){return new Jt({uniforms:i,side:de,vertexShader:`
      attribute vec3 pigment;
      attribute vec2 coat;
      varying vec3 world,albedo,local;
      varying vec2 wing;
      void main(){
        albedo=pigment;
        local=position;
        wing=coat;
        world=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }
    `,fragmentShader:`
      ${Ln}
      uniform float editorial;
      varying vec3 world,albedo,local;
      varying vec2 wing;

      float speck(vec2 p,vec2 origin,float r){
        vec2 u=(p-origin)/r;
        vec2 d=abs(vec2(u.x+.17*u.y,u.y-.25*u.x));
        float dist=max(.768*(d.x+d.y),max(d.x,d.y*.927));
        float aa=fwidth(dist)*.51+.067;
        return 1.-smoothstep(1.-aa,1.+aa,dist);
      }

      float spots(vec2 p){
        // Individual ventral markings mostly behind the last gill pair.
        float a=speck(p,vec2(-.037,-.109),.013);
        a+=speck(p,vec2(-.021,-.131),.006);
        a+=speck(p,vec2(-.043,-.149),.004);
        a+=speck(p,vec2(-.062,-.14),.0066);
        float b=speck(p,vec2(.079,-.181),.012);
        b+=speck(p,vec2(.04,-.192),.0072);
        b+=speck(p,vec2(.061,-.205),.0084);
        b+=speck(p,vec2(.085,-.219),.0048);
        b+=speck(p,vec2(.015,-.247),.0056);
        return (a*.675+b*.526)*(1.-smoothstep(-.046,.003,local.y));
      }

      void main(){
        vec3 eye=cameraPosition-world,v=normalize(eye);
        vec3 n=normalize(cross(dFdx(world),dFdy(world)));
        float flux=fluxAt(world);
        float sunward=dot(n,transmitted);
        float glancing=1.-clamp(dot(v,n),0.,1.);
        float ripple=smoothstep(.094,.738,flux);
        float spec=pow(max(0.,dot(n,normalize(transmitted+v))),18.);
        float edge=smoothstep(.174,.295,wing.x);
        float lip=(1.-smoothstep(.0,.072,wing.y))*edge;
        float trailing=smoothstep(.744,.99,wing.y)*edge;
        float shoulder=smoothstep(.24,.92,local.z);
        vec3 pigment=albedo*(1.-spots(local.xz)-.382*trailing);
        // Blue upwelling and grazing light wrapping around the thin
        // pectorals. The cut of each plane varies with the wing stroke.
        float bounce=clamp(dot(n,vec3(.513,-.764,.39)),0.,1.);
        float scatter=.681+.248*sunward+.231*bounce;
        vec3 c=pigment*scatter*vec3(.839,.937,1.);
        c+=vec3(.018,.049,.107)*(glancing*glancing+.719*bounce);
        c+=vec3(.001,.012,.056);
        c+=vec3(.103,.211,.316)*spec*(.45+ripple);
        c+=pigment*vec3(.146,.19,.199)*(ripple+.192)*(.86+.498*sunward);
        c+=vec3(.189,.275,.269)*lip*(.28+glancing+.41*ripple);
        c*=1.-.128*shoulder;
        float T=exp(-.027*max(0.,length(eye)-16.));
        vec2 uv=screenUV();
        vec3 water=fogColor(-cameraPosition.y);
        c=mix(water,c,T);
        // The wing passes briefly through the shaded side of the inlet.
        // Let the diffuse return stay blue in this part of the frame.
        float overhead=1.-smoothstep(.33,.51,uv.y);
        float west=1.-smoothstep(.377,.613,uv.x+.123*(.348-uv.y));
        float shade=mix(west,overhead,portrait);
        c=mix(c,c*vec3(.19,.254,.303)+water*.348,shade*editorial);
        float distant=smoothstep(7.,18.,abs(eye.y));
        if(distant>0.)c=mix(c,column(uv),distant);
        gl_FragColor=vec4(c,1.);
      }
    `})}var{sin:le,cos:qe}=Math,v1=[[0,.419,-.583,0,.131],[.101,.414,-.427,.009,.112],[.186,.406,-.349,.008,.096],[.235,.347,-.304,.01,.083],[.312,.265,-.285,.012,.072],[.439,.191,-.277,.021,.061],[.567,.124,-.257,.024,.042],[.692,.081,-.213,.021,.029],[.804,.046,-.175,.018,.022],[.896,.022,-.121,.014,.016],[.963,.004,-.071,.013,.008],[1,-.014,-.015,.014,.001]],Hu=[[0,0],[.018,.28],[.26,1],[.67,.66],[1,0],[.64,-.51],[.27,-.88],[.078,-.7],[.013,-.27]],_1=[13886710,11325156,9287135,6986703,4816321,3238320,1788056,601717,268888],y1=[[10216959,13891583],[3443946,1471956],[1462701,866435],[733803,999569],[10145018,12050943],[8962029,8565222],[5868740,7576782],[400723,9568],[403817,672925]];function M1(i,t,e){if(i<4&&t<3){if(t===0&&i<3)return e?2319024:803983;if(t===1&&i===2)return e?2648249:539521}if(t>=4&&t<=6){let n=Math.max(0,Math.floor(.825*i+1.18*(t-4)+(e?.13:-.11)));return Ae(_1[Math.min(8,n)],(t===6?.908:.995)+((i+2*t)%3===1?-.083:.065)*(e?1:-.33))}return t===7&&i===0?e?9683945:8432347:i>=4&&t===8?e?2774430:3895983:i>=6&&t===0?e?11132927:8570361:y1[t][e]}function dr(i){let t=(i+1.684)*ie/6.62+.097*le(.37*i);return t-.694*le(t/3+1.94)-.234*le(2*t/3+3.88)}function el(i){return qe(i+.217*(1-qe(i)))}function b1(i){let t=v1.map(([n,s,r,o,a],c)=>{let l=Hu.map(([u,h],d)=>{let p=d===2||d===6?.043*qe(c*2.7):d===5||d===3?.052*le(c*2.38):0;return[i*n,o+h*a,Tt(s,r,u+p)]});return{shape:l,points:l.map(u=>u.slice()),x:n,y:o,z:Tt(s,r,.3),center:ft()}});function e(n){let s=dr(n),r=0,o=0;for(let a=0;a<t.length;a++){let c=t[a],l=Math.max(0,(c.x-.187)/.813),u=2.134*l,h=i*(.063*le(n*.532-.49)+.042*le(.27*n)),d=s-u+h,p=el(d),x=((.085+.224*l+.95*l*l)*p+.103*l*l+.091+.064*el(d-.82)-i*(.072+.056*qe(.26*n))*nt(.08,.58,l))*nt(0,.255,l);if(a){let S=c.x-t[a-1].x;r+=S*qe(x),o+=S*le(x)}c.center.set(i*r,o,c.z);let m=.426*l*le(d-.36)+.138*l*el(d-.8),f=le(x),y=qe(x),b=le(m),v=qe(m);for(let S=0;S<c.points.length;S++){let w=c.points[S],C=c.shape[S],I=C[2]-c.z,M=C[1]*v-I*b;w[0]=i*(r-M*f),w[1]=o+M*y,w[2]=c.z+I*v+C[1]*b}}}return{section:t,bend:e}}var ku=qe(Vi),Vu=le(Vi);function nl(i,t){return .039*le(t-2.27)+.013*le(2*t+1.54)+.135*le(.144*i-.59)+.08*le(.0662*i+1.34)+.082*le(.0334*i-.343)}function fr(i){return .047*qe(.165*i+.791)-.046*le(.098*i-.451)+.021*le(.264*i+1.4)-.033*qe(.043*i-.042)}function il(i,t){return .049*qe(t-2.71)+.041*le(.184*i+1.16)+.033*le(.118*i-.983)+.02*le(.048*i+.278)}function S1(i,t=0){let e=dr(i),n=nl(i,e),s=fr(i),r=i-.329,o=i+.598,a=dr(r),c=dr(o),l=_a+(nl(o,c)-nl(r,a))/(o-r),u=Math.atan2((fr(o)-fr(r))/(o-r),l),h=(il(o,c)-il(r,a))/(o-r);return{phase:e,x:ku*s-Vu*n,y:il(i,e),z:Vu*s+ku*n,pitch:-.416-.046*t-.51*h+.024*le(.187*i),yaw:-Vi+u,roll:.044+.069*t+.083*le(.249*i+.482)+.037*le(e-.535)+.026*le(.113*i+.273)}}function Gu(i,t,e){let n=zi(i,"Mobula"),s=new $n,r=[],o=new Map,a=[-1,1].map(v=>{let{section:S,bend:w}=b1(v);for(let{points:R,x:U}of S)R.forEach((F,O)=>o.set(F,[U,Hu[O][0]]));let C=s.points.length;for(let R=3;R<S.length;R++)s.join(S[R-1].points,S[R].points,(U,F)=>M1(R-1,U,F),R%3===0);let I=S.at(-1).points;for(let R=2;R<I.length;R++)s.tri(I[0],I[R-1],I[R],13038847);let{roll:M,socket:_,animate:E}=Bu(s,S[2].points,v);return r.push({start:C,roll:M,socket:_}),{section:S,bend:w,animate:E}}),c=pu(t,n,a),l=28,u=ft(),h=ft(),d=ft(),p=s.points.length,g=Hi(s,l,6,(v,S,w)=>Ae(S>=3?1865942:1131402,1.14-v/l*.62+.07*w)),x=s.bind(n,zu(t),"Disco, pinne cefaliche e coda"),m=s.points.flatMap(v=>o.get(v)??[0,0]);x.geometry.setAttribute("coat",new ce(m,2)),x.geometry.userData={parts:r,whip:p,links:l};let f,y,b;return{reframe(v){b=v.portrait,f=Ma(v),y=f.radius,n.scale.setScalar(y)},update(v,S,w){if(n.visible=w&&Math.abs(v-f.y)<27,!n.visible)return c(v);let{x:C,y:I,z:M,phase:_,pitch:E,yaw:R,roll:U}=S1(S,b);n.position.set(f.x+y*C,f.y+y*I,f.z+y*M),n.rotation.set(E,R,U,"YXZ");for(let{bend:O,animate:L}of a)O(S),L(S,_);u.set(0,.002,-.478);for(let O=0;O<=l;O++){let L=O/l,z=S-L*2.613,N=nt(0,.35,L),Y=fr(z)-fr(S),j=N*(.173+.402*L+.217*le(z*.55-3*L)+.119*qe(z*.28)+.72*Y+.58*(R+Vi)),Z=N*(.235+.268*L+.136*le(3.42*L-z*.72)-.105*qe(dr(z)-3*L)-.316*U+.44*(E+.416));h.set(le(j)*qe(Z),le(Z),-qe(j)*qe(Z)),O&&u.addScaledVector(h,1.217/l),g(O,u,h,.018*(1-L)**3+.0057*(1-L)+.00191)}s.update(),n.updateMatrixWorld(),c(v),d.set(.235,.055,.388).applyMatrix4(n.matrixWorld);let F=1-b*nt(1.3,4.1,Math.abs(v-f.y));e.light(d,.032*y,[0,.35,.87],.258*F)}}}var pr=[[[-1,8,0],[6,4,9],[32,-18,18],[7,-14,8],[-1,-13,0]],[[42,36,0],[47,22,32],[44,-11,32],[40,-43,18],[51,-66,0]],[[74,54,0],[89,29,44],[90,6,49],[72,-44,39],[62,-75,0]],[[121,66,0],[145,28,54],[136,-15,59],[125,-54,51],[91,-99,0]],[[190,56,0],[197,7,48],[192,-25,54],[181,-61,47],[150,-111,0]],[[235,27,0],[239,13,39],[236,-27,46],[221,-68,37],[203,-104,0]],[[271,-7,0],[272,-15,27],[269,-44,31],[258,-68,29],[247,-97,0]],[[303,-40,0],[302,-47,15],[300,-56,17],[294,-79,14],[286,-89,0]]],pe=[16769413,16759609,16750113,16217098,15225346,13976320,11613184,9907462,7155743],w1=[16777215,16317695,14478844,12835312,10403298,8430024,6719657,5273756],T1=["01 23 54 34","12 33 44 56","01 23 34 56","21 43 45 67","12 32 44 56","23 43 55 67","12 34 44 56"];function E1(){let i=new Ee,t=[];for(let s of[-1,1]){let r=(R,U,F=0)=>[R/405-.43,(U+R*.16)/405,s*F/405];for(let R=1;R<pr.length;R++){let U=R===3||R===5||R===7?w1:pe,F=pr[R-1].map(L=>r(...L)),O=pr[R].map(L=>r(...L));T1[R-1].split(" ").forEach(([L,z],N)=>{let Y=[F[N],O[N],O[N+1],F[N+1]];(R+N)%3===1&&Y.push(Y.shift()),i.quad(...Y,U[L],U[z])})}let o=pr[0].map(R=>r(...R));i.tri(r(14,-4),o[0],o[1],16771999).tri(r(14,-4),o[1],o[2],8592387).tri(r(14,-4),o[2],o[3],6626820).tri(r(14,-4),o[3],o[4],16755498).tri(r(14,-4),r(31,-19),o[2],6166545),i.ellipsoid(r(62,13,42),[.036,.036,.021],11943942,9,4),i.ellipsoid(r(62,13,49),[.031,.031,.023],860987,10,5),i.ellipsoid(r(60,12,54),[.026,.028,.017],527905,8,4),i.ellipsoid(r(59,19,59),[.009,.008,.004],16515071,6,3),i.ellipsoid(r(66,9,61),[.004,.003,.003],8507629,5,3);let a=r(411,-6),c=r(368,-86),l=r(376,-176),[u,h,d,p,g]=pr.at(-1).map(R=>r(...R)),x=r(315,-65,17);i.tri(u,x,a,pe[1]).tri(x,r(321,-74,18),a,pe[2]).tri(r(321,-74,18),a,c,pe[3]).tri(r(321,-74,18),c,l,pe[4]).tri(r(321,-74,18),l,g,pe[5]).tri(g,x,r(321,-74,18),pe[4]).tri(x,g,p,pe[4]).tri(x,p,d,pe[3]).tri(x,d,h,pe[4]).tri(x,h,u,pe[3]);let m=r(154,49,20),f=r(164,100),y=r(233,94),b=r(190,71,14);i.tri(r(110,52),f,m,pe[1]).tri(m,f,y,pe[3]).tri(m,b,y,pe[2]).tri(b,y,r(302,34),pe[4]).tri(m,b,r(302,34),pe[5]).tri(m,r(302,34),r(251,-5),pe[3]).tri(m,r(251,-5),r(205,7,31),pe[5]),i.rod(f,y,.005,.0028,16763987,4);let v=r(171,-157,32);i.tri(r(91,-85,8),r(141,-112,35),v,pe[4]).tri(r(91,-85,8),r(145,-85),r(141,-112,35),pe[5]).tri(r(91,-85,8),v,r(145,-85),pe[3]);let S=r(123,-51,49),w=r(205,-66,79),C=r(245,-158,96),I=r(162,-111,84),M=r(219,-98,91),_=r(176,-91,92),E=i.positions.length/3;i.tri(S,w,M,pe[3]).tri(S,M,_,pe[2]).tri(_,M,C,pe[3]).tri(S,_,I,pe[1]).tri(_,I,C,pe[2]).tri(S,w,C,pe[5]).tri(S,C,I,pe[4]);for(let R=E;R<i.positions.length/3;R++)t.push([R,(i.positions[R*3]-S[0])*3.32])}let e=i.geometry(),n=new Float32Array(i.positions.length/3);for(let[s,r]of t)n[s]=r;return e.setAttribute("pectoral",new ce(n,1)),e}var A1=[[15.8,.761,.722,.607,.681,.138,.213,.082,.14],[11.3,.653,.556,.442,.565,.084,.132,.061,.398],[13.94,.671,.401,.629,.513,.038,.085,.052,.52],[12.34,.765,.361,.814,.489,.031,.054,.072,.02],[12.14,.843,.565,.81,.61,.039,.08,.056,-.46],[12.161,.894,.676,.935,.706,.03,.063,.067,3.54],[4.1,.548,.506,.207,.584,.026,.067,.059,.91],[-1.6,.59,.429,.106,.471,.021,.049,.044,3.18],[8.24,.61,.742,.341,.647,.03,.074,.069,.29],[3.15,.571,.678,.544,.613,.023,.058,.061,.14],[-6.5,.539,.606,.879,.661,.02,.046,.039,2.52]];function mr(i,t,e){let{rate:n,phase:s,beat:r,delay:o,anchor:a,rx:c,ry:l,rz:u,corner:h}=t,d=r*e+o,p=n*(e+.43*Math.sin(d)/r+.089*Math.sin(2*d)/r+.29*Math.sin(e*.57+o)),g=s+p-h*(Math.sin(2*(p+s))-Math.sin(2*s));return i.set(a.x-c*Math.sin(g),a.y+l*(.68*Math.sin(1.48*p)+.32*Math.sin(p*2.7+o)),a.z+u*(Math.cos(g)-1)+.06*u*Math.sin(p*2.4+o)),i}function Wu(i,t,e){let n=We(e+933),s=A1.map(([h,d,p,g,x,m,f,y,b],v)=>({pose:[2,h,d,p,g,x],w:m,mw:f,travel:y,phase:b,rate:v===0?.213:v===1?.334:.28+n()*.249,corner:v===0?.209:v===1?.144:0,beat:1.55+n()*1.23,delay:n()*8})),{mesh:r,stroke:o}=lr(i,"Pesci di barriera",t,E1(),s.length),a=new we,c=ft(),l=ft(),u=ft();return{fish:s,reframe(h){for(let d of s){let p=d.anchor=Re(h,...d.pose);d.length=Math.min(p.width,p.height*Tt(1.88,.587,h.portrait))*Tt(d.w,d.mw,h.portrait),d.rx=Math.min(p.width,1.95*p.height)*d.travel*Tt(.97,1.38,h.portrait),d.ry=d.rx*(d.w>.06?.121:.168),d.rz=d.w>.06?d.rx*.443+.127:Math.min(1.65,d.rx*.55+.21)}},update(h,d,p){if(r.visible=p&&h<-1.6&&Math.abs(s[0].anchor.y-h)<26,!!r.visible){for(let g=0;g<s.length;g++){let x=s[g],m=d*x.beat+x.delay,f=(.5+.5*Math.cos(m))**2.5;mr(a.position,x,d),mr(c,x,d+.19).sub(mr(l,x,d-.052)).normalize();let y=Math.atan2(c.z,-c.x),b=Math.sin(y);mr(l,x,d-.523).sub(a.position).normalize().negate(),mr(u,x,d+.362).sub(a.position).normalize();let v=Math.atan2(l.z*u.x-l.x*u.z,l.dot(u)),S=nt(.105,.69,Math.abs(v)),w=.136*b+.091*v+.052*Math.sin(.63*d+x.delay);a.rotation.set(w,y,-Math.asin(c.y),"YZX"),a.scale.setScalar(x.length),a.updateMatrix(),r.setMatrixAt(g,a.matrix);let C=v*.063+Math.sign(v)*S*(g<2?.161:.086);o.setXYZW(g,d*x.beat*4.29+x.delay+.96*Math.sin(m),.39+.572*f+.097*S,C,.95+.078*f)}o.needsUpdate=r.instanceMatrix.needsUpdate=!0}}}}var Ta={T:[0,7.86,0],A:[-1.216,6.861,-.2],B:[-1.545,6.406,-.37],C:[-2.017,6.504,-.48],D:[-3.128,4.636,-.16],E:[-3.83,4.575,-.3],F:[-4.675,3.033,.15],G:[-5.733,2.53,.24],H:[-5.997,1.891,.66],M:[1.134,5.905,-.28],N:[3.442,4.777,-.4],O:[4.41,3.78,-.3],a:[-.496,6.12,.36],b:[-1.898,5.212,-.01],c:[-1.93,4.666,.62],d:[-.664,4.831,.88],e:[-.601,3.954,1.24],f:[.047,4.879,.95],g:[.316,6.289,.12],h:[.542,5.509,.4],i:[.914,4.189,1.21],j:[1.912,3.761,.81],k:[2.572,4.502,-.05],l:[3.432,3.646,.26],m:[2.651,3.437,.64],n:[2.057,2.348,1.4],o:[2.622,2.247,1.1],p:[-1.412,4.103,1.1],q:[-1.213,2.995,1.86],r:[-.193,2.835,3.155],s:[-2.666,2.502,1.88],t:[-2.16,2.624,1.91],u:[-1.385,2.786,1.97],v:[-3.433,3.232,.85],w:[-3.77,3.253,.6],x:[-3.895,2.019,1.54],y:[-4.978,2.288,.69],z:[-4.662,2.789,.41],aa:[-3.242,1.156,2.46],ab:[-5.496,1.535,1.56],ac:[-1.508,1.319,3.2],ad:[1.339,1.187,2.73],af:[-1.982,5.964,-.32],ag:[-3.739,4.429,-.21],ah:[-5.043,2.136,.82],ai:[-1.979,3.424,1.3],aj:[-2.2,3.474,1.12],al:[.54,6.58,-.05],an:[-.401,3.284,1.64],ap:[4.57,2.716,.31],aq:[4.656,1.679,1.25],ar:[-6.552,1.651,1.4],as:[-6.374,1.111,2.47],at:[-7.046,1.31,1.45],am:[-6.738,.992,2.24],ak:[-6.71,.762,3.54],S:[6.15,1.65,-.55],U:[7.03,.94,-.23],J:[-7.84,.483,3.69],K:[-7.36,.896,6.1],L:[-7.971,.619,6.05],au:[-6.925,.867,6.12],av:[-6.27,.657,4.65],aw:[-4.94,.876,3.65],ax:[5.82,.96,.9],ay:[6.8,.79,.76],az:[.57,.33,3.7],ba:[2.484,5.024,-.078],bb:[.936,2.723,2.102],bc:[-.267,4.418,1.37],bd:[-1.956,5.564,-.094],be:[-2.386,4.982,.203],bf:[-1.371,1.709,3.35],bg:[-5.347,.862,2.766]},gi=[[-8.44,0,5.85],[-7.43,0,6.18],[-6.33,0,5.32],[-5.23,0,4.18],[-4.1,0,3.21],[-3.63,0,3.8],[-2.65,0,4.15],[-1.42,0,3.58],[-.35,0,4.01],[1.44,0,3.6],[2.98,0,2.45],[4.12,0,2.85],[5.04,0,1.58],[6.67,0,1.16],[7.34,0,.87],[8.46,0,.14]],nn=[16777215,16186367,14740475,12902142,11982585,8961791,6992634,5874174,4230910,2523642,1211645,553460,288234,23777,19407,14505],C1=["T A b 0, T b a 2, A B b 0, B C b 4, C af bd 2, af b bd 3, b C bd 3, C D af 0, D b af 2","D c be 1, c b be 0, b D be 1, b c a 0, c d a 0, c e d 5, d a e 8, a e f 11, f e bc 10, e i bc 11, i f bc 11","T a g 8, g a f 8, g f h 7, h f i 9, T g al 11, T al M 6, al g h 10","al h M 9, M h j 12, h i j 10, M j m 13, M m k 11, M k ba 4, k N ba 5, N M ba 1, k m l 12, k l N 8","N l O 10, l m ap 12, l ap O 11, O ap S 11, S ap ax 10, S ax U 4, U ax ay 9","m aq ap 12, ap aq ax 10, ax ay 14 9, ay U 15 8, 14 ay 15 10, 13 ax 14 11, 12 ax 13 12, aq 12 ax 11","E ag D 1, E w ag 2, E F w 1, D ag v 3, ag w v 4, D v c 0","v aj c 7, c aj p 6, aj ai p 6, c p e 6, p q e 6, v ai aj 6, v x ai 7, x s ai 7","ai s p 1, s t p 1, t u p 3, p u q 3, q u e 2, u an e 2, an u r 2, e i an 3, an i r 2","i r bb 11, r n bb 12, n i bb 11, i n o 13, i o j 10, j o m 10, m o aq 10, o n 10 13, n ad 10 11, n r ad 13","r ad az 14, az ad 9 14, ad 9 10 14, o 10 11 14, o 11 aq 12, aq 11 12 13","s r t 0, t r u 0, s ac bf 1, ac r bf 1, r s bf 0, s aa ac 1, aa 6 ac 1, ac 6 7 8, r ac 7 8, r 7 8 8, r 8 az 14, az 8 9 14","F w z 1, z w x 3, w v x 5, F z G 0, z y G 0, z x y 2, x ah y 1, G y ah 1, G ah H 1","x ab ah 0, ab ah H 1, H ar ab 0, ar as ab 0, ar at as 0, at am as 1, at J am 1, am J ak 0, ak J av 1, ak av as 2, as am ak 0, as av ab 4","K J au 0, au J av 1, L K au 0, L au 1 3, L 0 1 1, au av 1 3, av 1 2 7, av 2 3 8, av 3 aw 8","av aw bg 7, aw ab bg 7, ab av bg 6, ab aw x 8, aw 3 4 9, aw 4 x 8, x 4 aa 6, x aa s 5, 4 aa 5 5, aa 5 6 4"];function Xu(i){function t(p){return Ta[p]??gi[Number(p)]}for(let p of C1)for(let g of p.split(", ")){let[x,m,f,y]=g.split(" ");i.tri(t(x),t(m),t(f),nn[y])}let e=[-3.62,1.4,-3.6],n=[3.9,1.02,-4.1];function s(p,g,x){let m=p.split(" ");for(let f=1;f<m.length;f++)i.tri(t(m[f-1]),t(m[f]),g,nn[x[f-1]])}let r=[-8.38,.396,3.54];s("0 L K J at",r,[3,2,3,4]),i.tri(gi[0],r,e,nn[4]).tri(Ta.at,r,e,nn[4]),s("at ar H G F E D C B A T",e,[1,0,2,4,3,2,0,2,4,1]),s("T M N O S U 15",n,[6,2,5,8,7,9]);let o=[0,2.77,-4.76];i.tri(Ta.T,e,o,nn[3]).tri(Ta.T,o,n,nn[9]);let a=[[-8.3,0,-1.7],[-4.7,0,-5.4],[-1.12,0,-6.2],[3,0,-5.78],[6.38,0,-3]],[c,l,u,h,d]=a;return i.tri(gi[0],e,c,nn[4]).tri(c,e,l,nn[5]).tri(l,e,u,nn[7]),i.tri(e,u,o,nn[6]).tri(o,u,n,nn[9]).tri(u,h,n,nn[8]),i.tri(h,d,n,nn[9]).tri(d,gi.at(-1),n,nn[11]),a}var xr=[0,.17,1.43,4.52,4.42,4.15],qu=(i,t)=>t.map(([e,n,s])=>[e+xr[i],n,s]),ol=[[-10.006,-1.221,4.69],[-8.862,-1.015,5.35],[-7.883,-.844,5.09],[-7.734,-.642,4.23],[-6.875,-.631,4.94],[-6.772,-1.212,5.67],[-5.546,-.848,5.71],[-4.174,-.688,5.11],[-3.177,-.692,4.799],[-2.345,-.516,4.36],[-1.193,-.785,4.9],[-.08,-.589,4.23],[.941,-.969,4.28],[2.971,-.688,3.3],[5.518,-.796,2.6],[8.866,-.685,.51]],al=[[-11.349,-1.796,3.9],[-10.926,-1.812,4.14],[-10.061,-1.656,4.58],[-9.085,-1.483,4.85],[-7.712,-1.314,5.1],[-7.765,-2.255,5.77],[-6.28,-2.09,7.28],[-5.224,-1.808,7.4],[-3.949,-2.476,7.63],[-1.887,-2.033,7.49],[-1.183,-1.36,6.83],[-.243,-2.543,7.07],[1.375,-1.54,5.194],[3.783,-2.394,4.48],[5.345,-2.563,4.291],[9.719,-1.463,.67]],cl=[[-10.394,-2.528,3.09],[-10.34,-2.641,3.72],[-9.718,-2.852,4.32],[-9.099,-2.719,5.02],[-8.322,-3.354,5.49],[-8.034,-3.866,5.857],[-7.477,-3.924,6.496],[-5.632,-3.947,7.137],[-3.629,-3.022,7.86],[-2.746,-3.677,8.52],[-.83,-4.054,7.58],[.027,-3.713,7.25],[1.305,-2.908,5.92],[2.981,-3.817,5.74],[5.562,-3.757,4.63],[8.751,-3.841,.75]],ll=[[-5.246,-4.685,2.1],[-6.131,-3.947,2.66],[-7.43,-3.787,3.481],[-7.958,-4.049,4.92],[-8.182,-4.712,5.615],[-7.431,-6.24,6.82],[-7.061,-5.05,6.414],[-5.51,-4.671,6.56],[-3.692,-4.482,8.1],[-2.123,-4.384,8.86],[-.723,-4.169,7.618],[1.235,-5.942,7.6],[1.018,-4.388,6.11],[3.294,-4.039,6.45],[5.929,-5.59,4.948],[7.612,-5.391,1.83]],hl=[[-2.663,-8.359,1.34],[-3.972,-6.719,2.11],[-5.247,-6.854,2.99],[-5.821,-6.298,3.571],[-6.434,-6.643,3.68],[-6.815,-7.02,4.85],[-6.212,-6.854,5.009],[-5.092,-6.773,5.953],[-3.526,-5.357,6.55],[-1.446,-7.465,7.173],[.142,-7.33,6.44],[1.09,-8.436,5.72],[3.635,-7.79,5.63],[5.216,-7.834,4.89],[5.724,-6.727,4.72],[6.579,-8.017,1.05]],gr=qu(4,[[-5.94,-9.69,1.12],[-5.73,-10.51,2.76],[-5.52,-9.77,3.97],[-5.49,-11.72,4.55],[-5.01,-10.61,4.99],[-4.85,-10.37,5.11],[-3.63,-11.14,5.38],[-2.97,-11.32,6.544],[-2.43,-10.73,6.772],[-.28,-10.5,6.86],[.78,-10.27,5.91],[1.27,-11.51,5.32],[1.9,-9.98,5.14],[2.44,-9.87,4.37],[2.44,-10.96,3.33],[2.06,-10.07,1.24]]),Ea=qu(5,[[-4.83,-12.36,-.5],[-3.17,-14.5,2.38],[-1.6,-14.15,3.01],[.13,-15.21,4.14],[1.56,-13.02,4.65],[2.99,-14.31,3.15],[4.3,-12.46,1.7]]),sl=[.28+xr[5],-22.67,1.85],_t=[15335423,11337727,7471103,4520447,1306360,57338,314102,44511,36039,31928,222896,21417,17572,13460,9323,137554],R1=[[gi,ol,"34 23 35 33 32 45 45 64 56 68 78 87 89 98 99","001101100100110"],[ol,al,"10 20 01 13 32 22 31 76 34 46 68 68 89 96 76","010100110101011"],[al,cl,"69 78 7a 78 77 43 9a a8 87 85 79 55 8a 67 89","000100101011010"],[cl,ll,"99 78 56 43 57 88 a9 57 35 42 9b 68 87 ba dc","011110011000010"],[ll,hl,"89 65 78 87 68 a9 87 98 cc bc db de cc ac bc","000101010111010"],[hl,gr,"8a ab 89 9a 8b bb ba ab bc cd bd cb ba ac ac","011010011010110"]];function rl(i,t,e,n,s,r){let o=s.map((a,c)=>.41*a+.43*e[c]+.16*t[c]);o[2]+=.083,i.tri(t,e,o,_t[r]).tri(e,s,o,_t[r+2]),i.tri(t,o,s,_t[r+1]).tri(e,n,s,_t[r+4]),i.tri(t,s,n,_t[r+2])}function Yu(i,t){let e=i.positions.length,n=new Map([["2.0",[-10.648,-3.379,4.14,3,!0]],["2.2",[-9.198,-3.54,5.36,6]],["2.3",[-8.513,-3.458,5.95,7,!0]],["2.9",[-1.355,-3.545,8.52,4]],["2.10",[-.195,-3.239,7.823,6]],["3.2",[-8.603,-5.18,5.446,5]],["3.4",[-8.071,-5.771,6.354,7,!0]],["3.6",[-5.917,-6.682,8.341,7]],["3.8",[-4.235,-4.303,8.74,4]],["3.12",[1.079,-4.094,7.45,8]],["4.5",[-6.985,-7.425,7.237,8]],["4.6",[-5.325,-6.324,6.817,10]],["4.8",[-3.249,-7.654,8.52,9]],["4.9",[.872,-6.738,7.64,9]],["4.13",[5.31,-7.691,5.68,10]],["4.14",[7.04,-7.154,4.736,10]],["5.1",[-1.88,-12.05,3.78,5]],["5.5",[.083,-14.41,6.31,7]],["5.12",[7.278,-12.823,7.305,9,!0]]]),s=[-7.078,-2.176,6.446];R1.forEach(([c,l,u,h],d)=>{u.split(" ").forEach(([p,g],x)=>{let m=[c[x],c[x+1],l[x+1],l[x]];h[x]==="1"&&m.push(m.shift());let[f,y,b,v]=m,S=d+"."+x;if(S==="1.5"){i.tri(f,y,s,_t[2]).tri(f,s,v,_t[3]),i.tri(y,b,s,_t[1]);return}if(S==="1.8"){let I=[-2.393,-1.867,7.586];i.tri(f,y,I,_t[4]).tri(y,b,I,_t[5]),i.tri(b,v,I,_t[2]).tri(v,f,I,_t[4]);return}if(S==="1.13"){let I=[4.125,-1.056,4.07];i.tri(f,y,I,_t[5]).tri(I,y,b,_t[7]),i.tri(b,v,I,_t[9]).tri(v,f,I,_t[8]);return}if(S==="2.5"){i.tri(f,b,s,_t[6]).tri(s,y,b,_t[9]),i.tri(b,v,f,_t[3]);return}if(S==="2.6"){let I=[-5.958,-3.618,7.734];i.tri(f,y,I,_t[8]).tri(y,b,I,_t[10]),i.tri(v,f,I,_t[8]).tri(v,I,b,_t[11]);return}if(S==="2.8"){let I=[-2.994,-2.533,8.314];i.tri(f,y,I,_t[9]).tri(y,b,I,_t[8]),i.tri(b,v,I,_t[7]).tri(v,f,I,_t[6]);return}if(S==="3.5"){let I=[-7.476,-4.721,7.73],M=[-6.823,-6.847,7.509];i.tri(f,y,I,_t[2]).tri(y,b,I,_t[4]),i.tri(b,v,M,_t[9]).tri(v,f,M,_t[8]),i.tri(f,I,M,_t[6]).tri(I,b,M,_t[8]);return}if(S==="3.7"){let I=[-4.831,-3.779,8.638];i.tri(f,y,I,_t[5]).tri(y,b,I,_t[4]),i.tri(b,v,I,_t[5]).tri(v,f,I,_t[7]);return}if(S==="4.7"){let I=[-4.652,-6.127,8.543],M=[-3.24,-5.19,8.926],_=[-3.975,-7.552,9.491],E=[-4.66,-9.604,8.975];i.tri(f,y,b,_t[10]).tri(v,f,I,_t[11]),i.tri(I,f,M,_t[7]).tri(I,M,_,_t[8]),i.tri(_,M,E,_t[9]).tri(I,_,E,_t[6]),i.tri(f,E,M,_t[11]).tri(f,b,E,_t[12]),i.tri(v,I,E,_t[11]).tri(v,E,b,_t[12]);return}let w=n.get(S),C=w?.[4];C?rl(i,f,y,b,w.slice(0,3),w[3]):i.tri(f,y,b,_t[parseInt(p,16)]),w&&!C?rl(i,f,b,v,w.slice(0,3),w[3]):i.tri(f,b,v,_t[parseInt(g,16)])})});let r=[0,2,4,7,10,13,15];for(let c=0;c<Ea.length-1;c++){let l=Ea[c],u=Ea[c+1];for(let g=r[c];g<r[c+1];g++)i.tri(gr[g],gr[g+1],l,_t[10+g%4]);i.tri(gr[r[c+1]],l,u,_t[10+c%3]);let h=[[-4.23,-16.24,1.2],[-2.56,-17.56,2.652],[-.59,-19.08,3.46],[1.01,-16.32,4.24],[2.18,-16.61,3.76],[3.57,-15.08,2.326]][c];h[0]+=xr[5];let d=[[-4.85,-19.85,4.17],[-2.94,-21.11,4.53],[-1.42,-20.4,4.01],[1.78,-21.46,5.3],[2.9,-19.72,5.68],[4.72,-18.64,4.683]];d[c][0]+=xr[5];let p=[7,8,7,9,10,8][c];rl(i,l,u,h,d[c],p),i.tri(l,h,sl,_t[p+1]).tri(u,h,sl,_t[p+3])}let o=[gi[0],...t,gi.at(-1)];[ol,al,cl,ll,hl,gr,Ea].forEach((c,l)=>{let u=[1.16,1.32,1.19,1.1,.94,.76,.53][l],h=[c[0],...t.map(([d,,p],g)=>[d*u+xr[Math.max(0,l-1)]+Math.sin(g+l-1)*.31,(c[0][1]+c.at(-1)[1])/2+Math.cos(g+l)*.48,p*u-.62]),c.at(-1)];h[1][0]+=[0,0,.933,2.324,1.03,0,0][l];for(let d=0;d<6;d++){let p=o[d],g=o[d+1],x=h[d+1],m=h[d];if(d===0&&l===3){let f=[-9.236,-2.98,1.83],y=[-10.45,-3.879,1.254],b=[-10.027,-3.69,2.05],v=[-9.806,-4.987,.42];i.tri(p,f,x,_t[10]).tri(g,x,f,_t[9]),i.tri(p,g,y,_t[7]).tri(g,f,y,_t[8]),i.tri(f,p,b,_t[5]).tri(p,v,b,_t[2]),i.tri(v,f,b,_t[5]).tri(p,y,v,_t[5]),i.tri(y,f,v,_t[6]),i.tri(p,x,m,_t[10])}else i.quad(p,g,x,m,_t[6+l+d%3],_t[7+l])}o=h});for(let c=0;c<6;c++)i.tri(o[c],o[c+1],sl,_t[12+c%4]);for(let c=e;c<i.positions.length;c+=3){let l=Math.min(1,Math.max(0,(-i.positions[c+1]-2.36)/5.5));i.positions[c]-=Math.max(0,i.positions[c]+6.91)*l*.277}}function I1({positions:i,colors:t}){let e=i.length/9,n=new Map,s=Array.from({length:e},()=>[]),r=0;for(let c=0;c<e;c++){let l=[0,3,6].map(u=>i.slice(9*c+u,9*c+u+3).join(","));for(let u=0;u<3;u++){let h=l[u],d=l[(u+1)%3],p=h<d?h+"/"+d:d+"/"+h,g=h<d?1:-1,x=n.get(p);if(!x)n.set(p,{i:c,dir:g});else{let m=-g*x.dir;s[c].push([x.i,m]),s[x.i].push([c,m])}}}let o=new Int8Array(e),a=[0];o[0]=1;for(let c of a){for(let[y,b]of s[c])o[y]||(o[y]=o[c]*b,a.push(y));let[l,u,h,d,p,g,x,m,f]=i.slice(9*c,9*c+9);r+=o[c]*(l*(p*f-g*m)-u*(d*f-g*x)+h*(d*m-p*x))}for(let c=0;c<e;c++)if(o[c]*r<0)for(let l of[i,t])for(let u=9*c;u<9*c+3;u++){let h=l[u];l[u]=l[u+3],l[u+3]=h}}function Zu(){let i=new Ee;return Yu(i,Xu(i)),I1(i),i}function $u(i=!1,t={}){return new Jt({uniforms:t,vertexShader:Zc,side:de,defines:i?{VAPOUR:1}:{},fragmentShader:`
    ${Yn}
    varying vec3 normalW,albedo,world;
    void main() {
      vec3 n=gl_FrontFacing?normalW:-normalW;
      float sun=dot(normalize(vec3(-.69,.75,.32)),n);
      vec3 c=albedo*(.975+.145*sun)+vec3(.01,.014,.026);
      #ifdef VAPOUR
        c=mix(c,vec3(.76,.889,1.),.24)+vec3(.046,.062,.059);
        // Increasing optical path through the hazy western sky. Integrate
        // toward the same sky colour as the horizon behind the crystals.
        vec2 uv=screenUV();
        float east=smoothstep(.454,.57,uv.x);
        float air=mix(east,smoothstep(.292,.411,uv.y),portrait);
        c=mix(skyColor(uv),c,air);
      #endif
      float depth=smoothstep(.35,2.15,-cameraPosition.y);
      c=mix(c,vec3(.0,.61,.79),depth);
      gl_FragColor=vec4(c,1.);
    }`})}function Ju(i){let t=new Ee,e=1054246,n=1451066,s=3490136,r=13425644,o=16449535,a=16749861,c=14644753,l=[[.096,.042,.183,.095],[.053,.168,.236,.17],[0,.403,.247,.202],[-.073,.68,.197,.167],[-.17,.77,.219,.182],[-.211,.937,.18,.148],[-.184,1.012,.025,.028]],u;l.forEach(([d,p,g,x],m)=>{let f=Array.from({length:10},(y,b)=>{let v=b*Math.PI*.2;return[d-g*Math.cos(v),p-.044*Math.cos(v),Math.sin(v)*x]});u&&t.join(u,f,(y,b)=>{let v=y===0||y===9||y===1||y===8;return m<5&&v?y===0||y===9?o:b?14150136:r:m===6?s:y%3===0?n:e},m%2),u=f});for(let d of[-1,1]){t.ellipsoid([-.255,.82,d*.139],[.111,.108,.042],15990271,7,3),t.ellipsoid([-.3,.827,d*.18],[.036,.036,.018],463653,6,3),t.ellipsoid([-.31,.839,d*.199],[.008,.009,.006],o,5,3),t.rod([.021,.038,d*.085],[-.17,.023,d*.102],.058,.044,c,5);let p=[-.084,.659,.17*d],g=[.162,.45,.156*d],x=[.297,.113,.259*d],m=[.085,.242,.232*d],f=[.026,.428,.26*d];t.tri(p,g,f,n).tri(f,g,x,e).tri(f,x,m,n).tri(m,p,f,s).tri(m,g,p,e).tri(g,m,x,e)}t.rod([-.39,.786,0],[-.548,.665,0],.075,0,a,6),t.rod([.148,.262,0],[.386,.053,0],.082,0,e,5);let h=t.mesh(i,$u(),"Pinguino sulla cengia");return h.position.set(-7.132,.898,5.94),h.rotation.y=.23,h.scale.setScalar(.942),h}function P1(i,t,e,n){let s=(.0179-106e-6*t+.00141*Math.cos(e*2.7))*(1-.639*n),r=e*.76+t*.088;return s*(i+3.46*(Math.sin(.0343*i+r)-Math.sin(r))+.658*(Math.sin(.121*i+.26*r)-Math.sin(.26*r)))}function Ku(i,t){let e=$u(!0,t),n=new jt;function s(l,u,h,d,p,g,x=0){let m=new Ee,f=[0,0,0],y=[.37,.46,-.13],b=[.51,.35,.17],v=[.77,.92,-.31],S=[1,.98,0],w=[.82,.38,.35],C=[.66,.25,.13],I=[.54,.18,.11],M=[.74,.56,.47],_=[.39,.33,.23],E=[.49,.18,-.21];m.tri(f,y,_,16777215).tri(_,y,b,12838651).tri(f,_,I,10212863).tri(_,I,b,14151935).tri(b,v,M,16777215).tri(M,v,S,12904703).tri(M,S,w,9162751).tri(M,w,C,9754879).tri(I,M,C,8831999).tri(I,b,M,15071999).tri(f,E,I,8832511).tri(y,E,f,12315647).tri(E,S,v,14547711).tri(E,I,w,8042746).tri(E,w,S,9297919).tri(E,y,b,14613247).tri(b,E,v,14220031).tri(I,C,w,8964863);function R(F,O,L,z,N){L*=.56;let Y=[F,O,L],j=[F+z,O+.075*N,L-.15],Z=[F+.62*z,O+N,L],lt=[F+.67*z,O+.32*N,L-.14],At=[F+.43*z,O-.056*N,L+.046],Ot=[F+.59*z,O+.48*N,L+.082];m.tri(Y,Z,Ot,16186879).tri(Z,j,Ot,14674943).tri(Y,Ot,At,15137023).tri(At,Ot,j,8963829).tri(Z,Y,lt,15465727).tri(j,Z,lt,12640767).tri(At,j,lt,8636142).tri(Y,At,lt,9294847)}x===1&&(R(.063,-.032,.22,.985,.404),R(.238,.088,.44,.753,.404),R(.488,.28,.14,.552,.61)),x===2&&(R(.18,.065,.388,.716,.275),R(.564,.03,.69,.458,.39)),x===3&&(R(.48,.16,.28,.59,.78),R(.36,-.036,.23,.483,.315));let U=new Je(m.geometry(),e,16);return U.name="Cirro",U.instanceMatrix.setUsage(Ne),U.frustumCulled=!1,i.add(U),{bank:U,base:[l,u,h,d*g,p]}}let r=[s(.731,12.721,-8.29,6.64,1.241,1,3),s(5.667,13.45,-9.6,6.7,2.425,1),s(1.48,8.66,-2.95,3.05,.718,1,2),s(-4.46,15.02,-39,8.76,1.74,-1,1),s(-13.33,14.89,-52.1,11.86,1.497,-1,1),s(5.713,9.201,-4.2,6.325,1.396,1,3)],o=[[.77,8.02,2.1,4.7,.58],[1.27,7.91,1.47,4.3,.33],[.15,8.44,-.45,2.8,.47],[-.09,8.073,1.92,-4.32,.56],[-12.6,18.3,-39,-10.2,.92],[.83,8.102,1.35,4.82,.435]],a=[16.2,21.65,13.43,42.57,56.17,18.86],c=[9.68,13.36,10.04,18.18,51.29,15.137];return(l,u,h,d)=>r.forEach(({bank:p,base:g},x)=>{if(p.visible=h>-2.61,!p.visible)return;let m=R=>g[R]+u*(o[x][R]-g[R]),f=m(2),y=P1(l,f,x,u),b=x===3||x===4?Math.max(0,Math.min(1,(1.59-d)*2.18))*(1-u):0,v=m(3)*(1-.18*b),S=u?c[x]:a[x],w=m(0)+3.46*b,C=Math.min(5.7,d)*(33.5-f),I=(u?1.1:.694)*C,M=(u?.991:.369)*C,_=Math.max(0,Math.floor((y-w-I-1.42*Math.abs(v))/S-.134)),E=_+p.instanceMatrix.count;p.scale.x=Math.sign(v),p.count=0;for(let R=_;R<E;R++){let U=(1+x*.7473)*R,F=w+(R+.133*Math.sin(5.4153*U))*S-y,O=Math.abs(v)*(1-.232*Math.sin(2.671*U));if(F+1.1*O<-I||F-1.1*O>M)continue;let L=m(4)*(1+.261*Math.sin(1.47*U)),z=x===2?1.055*(1-nt(-.35,1.57,F)):0,N=m(1)+(.199-.162*u)*Math.sin(3.594*U)+(1-u)*z;n.makeScale(O,L,L).setPosition(F*p.scale.x,N,f),p.setMatrixAt(p.count++,n)}p.instanceMatrix.needsUpdate=!0})}function ju(i,t,e){let n=We(e+742),s=[[2,15.14,.762,.466,.711,.516,12,.051],[2,10.11,.665,.776,.325,.637,8,.044],[2,-4.5,.527,.442,.148,.512,9,.041],[3,15.2,.577,1.52,.083,1.18,7,.027],[4,6.6,.918,.975,.76,.922,8,.021]].map(([l,u,h,d,p,g,x,m])=>({pose:[l,u,h,d,p,g],size:m,beads:Array.from({length:x},(f,y)=>({radius:.81+n()**2*1.34,offset:(y+n()*.64)/x,speed:.69+n()*.52,phase:n()*8,dx:n()-.5,dz:n()-.5}))})),r=new Jt({uniforms:t,transparent:!0,depthWrite:!1,vertexShader:`
      varying vec3 normalW, world;
      void main(){
        normalW=normalize(mat3(instanceMatrix)*normal);
        world=(instanceMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }
    `,fragmentShader:`
      ${cr}
      uniform float aspect;
      varying vec3 normalW, world;
      void main(){
        vec3 eye=cameraPosition-world;
        vec3 v=normalize(eye);
        vec3 n=normalize(normalW);
        vec3 r=reflect(-v,n);
        float sky=smoothstep(.59,.99,r.y);
        float fresnel=pow(1.-clamp(dot(v,n),0.,1.),1.92);
        float streak=pow(max(0.,dot(n,normalize(transmitted+v*.49))),13.);
        float back=pow(max(0.,dot(n,normalize(-transmitted+v*.82))),5.);
        float glint=sky*.71+streak+back*.71;
        vec3 c=mix(vec3(.0,.087,.33),vec3(.39,.944,1.),glint+fresnel);
        c+=streak*.56+back*.29;
        float alpha=clamp(.32+.88*fresnel+.9*glint,0.,1.);
        alpha*=smoothstep(3.,7.1,-world.y+.93)*(1.-smoothstep(19.,61.,-world.y)*.71);
        alpha*=smoothstep(1.,5.,-cameraPosition.y)*(1.-smoothstep(14.,42.,length(eye)));
        float tall=1.-smoothstep(1.055,1.097,aspect);
        alpha*=1.-tall*.95*max(smoothstep(.116,.232,-v.y),smoothstep(.149,.242,v.y));
        gl_FragColor=vec4(c,alpha);
      }
    `}),o=s.reduce((l,u)=>l+u.beads.length,0),a=new Je(new $s(1,1),r,o);a.frustumCulled=!1,a.name="Aria intrappolata",a.renderOrder=6,i.add(a);let c=new we;return{reframe(l){for(let u of s)u.anchor=Re(l,...u.pose),u.factor=Tt(1,.79,l.portrait)},update(l,u){let h=0;if(l<-1){for(let{anchor:{x:d,y:p,z:g},beads:x,factor:m,size:f}of s)if(!(Math.abs(p-l)>36))for(let y of x){let b=(y.offset+u*y.speed*.051)%1,v=f*m*y.radius*nt(0,.19,b)*(1-nt(.74,1,b));if(v<2e-4)continue;let S=y.phase+1.91*u;c.position.set(d+.35*y.dx+.33*Math.sin(.53*u+.57*p+b*4)+.065*Math.cos(S),p+(b-.5)*5.957+.084*Math.sin(S),g+.63*y.dz+.134*Math.cos(S*.56)),c.rotation.set(S*.24,S*.82,S*.43),c.scale.set(v,v*(1+.11*Math.cos(1.7*S)),v),c.updateMatrix(),a.setMatrixAt(h++,c.matrix)}}a.visible=h>0,a.count=h,h&&(a.instanceMatrix.needsUpdate=!0)}}}var Qu=`
  uniform float seconds, aperture, aspect, detail, portrait;
  uniform vec2 pixels, offset;
  ${ga}
  ${_s}
  vec3 illumination(vec3 p){
    float d=waterDepth(-cameraPosition.y);
    float day=daylight(d);
    vec3 c=vec3(.0,.012,.02)*(1.-smoothstep(68.,88.,d));
    if(day>0.){
      float depth=waterDepth(-p.y);
      float beam=inBeam(p);
      float flux=.29+.88*beam+1.06*beam*beam;
      c+=vec3(.55,.92,1.)*flux*day*daylight(depth);
    }
    if(emission.x+emission.y>0.)c+=lightOnSpeck(p)*2.27;
    if(emission.z>0.){
      c+=vec3(.451,.122,.016)*emission.z*localPower(p,deepLight);
    }
    return c;
  }
`;function td(i,t,e){let n=We(e+101),s=new He,r=[],o=[];for(let c=0;c<2270;c++){let l=n(),u=5.1+50*l*l;r.push(-11.5+u*(n()*1.42-.89),-145*n(),27-u);let h=.004+.018*n()**2;o.push(h,.23+.77*n(),n()*17)}for(let c=0;c<78;c++){let l=10.4+n()*26;r.push(-10.82+l*(n()-.49)*.63,-108.2-36.5*n(),27-l),o.push(.012+n()**2*.026,.439+.46*n(),n()*3.04)}s.setAttribute("position",new ce(r,3)),s.setAttribute("drift",new ce(o,3));let a=new Xs(s,new Jt({uniforms:t,depthWrite:!1,transparent:!0,blending:ci,vertexShader:`
      ${Qu}
      attribute vec3 drift;
      varying vec3 color;
      varying float focus;
      void main(){
        float phase=drift.z;
        float velocity=drift.y;
        vec3 p=position;
        // A sparse upwelling below the last animal. Its motes scatter
        // only light already reaching them from below.
        bool rising=position.y< -108.&&phase<3.12;
        float life=1.;
        p.y=-mod(-p.y+seconds*(.029+.052*velocity),145.);
        if(rising){
          float h=mod(-position.y-108.-seconds*(.052+.037*velocity),37.);
          p.y=-108.-h;
          life=smoothstep(.0,5.,h);
        }
        p.x+=.39*sin(.12*seconds+.35*phase+.54*p.y)+.18*sin(seconds*.25+phase);
        p.z+=.17*cos(.24*seconds+.57*p.y+phase);
        p.y+=.14*sin(seconds*.33+phase);
        float z=cameraPosition.z-p.z;
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
        float r=drift.x*pixels.y/max(1.,z*aperture);
        float coc=(1.-smoothstep(3.,16.,z))*.0038*pixels.y;
        float diam=max(1.38,1.82*r+coc);
        gl_PointSize=diam;
        focus=coc/diam;
        float intensity=clamp(r/diam*2.7,.38,1.)*velocity*life;
        intensity*=smoothstep(3.,11.,z)*(1.-smoothstep(23.,68.,z));
        intensity*=smoothstep(0.,2.8,-p.y)*(1.-smoothstep(131.,145.,-p.y));
        intensity*=smoothstep(-2.,7.,-cameraPosition.y);
        intensity*=(.88+.12*sin(phase+.42*seconds));
        intensity*=mix(.54,1.,smoothstep(-22.,-7.,p.x));
        color=illumination(p)*intensity*(rising?3.92:.91);
        if(gl_VertexID>=1380)color*=detail;
      }
    `,fragmentShader:`
      varying vec3 color;
      varying float focus;
      void main(){
        vec2 delta=gl_PointCoord*2.-1.;
        float r=dot(delta,delta);
        float a=(1.-smoothstep(.06,.91,r))*(1.-focus*.43);
        gl_FragColor=vec4(color,a);
      }
    `}));return a.name="Neve marina",a.renderOrder=12,a.frustumCulled=!1,i.add(a),(c,l)=>{a.visible=c<2,s.setDrawRange(0,l>0?c<-82?o.length/3:2270:1380)}}function ed(i,t,e){let n=We(e+172),s=[];for(let[f,y,b,v,S,w,C]of[[3,11.3,.857,1.48,.55,1.28,21],[4,17.1,.542,2.1,.134,1.73,9],[4,5.6,.737,1.229,.571,1.129,37],[4,-12,.702,.97,.635,.831,46],[5,17.8,.872,2.17,.816,1.74,9],[5,1.59,.841,.92,.754,.902,32],[6,-4.7,.661,.52,.62,.56,22],[5,7.23,.73,.45,.56,.628,96],[6,8.48,.698,.46,.452,.563,69]])for(let I=0;I<C;I++){let M=(n()-.5)*.331;s.push({pose:[f,y+4*(n()-.5),b+M,v,S+M,w],h:14*(n()-.5)+M*9,size:.008+n()**3*.032,phase:n()*ie,speed:.19+n()*.41,gain:.21+n()*.44})}let r=Array.from({length:148},()=>({lateral:(n()-.5)*3.54,height:(n()-.5)*2.68,start:n(),phase:n()*ie,rate:.921+n()*.21,size:.005+n()**3*.021,gain:.047+n()*.328})),o=new Ee,a=[.31,1,.28],c=[-.76,-.38,-.1],l=[.75,-.27,.41],u=[.2,.19,-.75];o.tri(a,c,l,11862015).tri(a,u,l,8578815).tri(c,l,u,4822987).tri(a,u,c,5024462);let h=new Je(o.geometry(),new Jt({uniforms:t,transparent:!0,side:de,forceSinglePass:!0,depthWrite:!1,blending:ci,vertexShader:`
      ${Qu}
      attribute vec3 pigment;
      varying vec3 color;
      void main(){
        vec3 world=(instanceMatrix*vec4(position,1.)).xyz;
        vec3 n=normalize(mat3(instanceMatrix)*normal);
        vec3 keyDir=transmitted;
        if(emission.x>0.)keyDir=normalize(bellLight.xyz-world);
        if(emission.y>0.)keyDir=normalize(lureLight.xyz-world);
        if(emission.z>0.)keyDir=normalize(deepLight.xyz-world);
        float key=abs(dot(n,keyDir));
        float fade=smoothstep(3.,11.,cameraPosition.z-world.z);
        color=pigment*instanceColor*fade*(.31+1.32*key*key)*illumination(world);
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }
    `,fragmentShader:"varying vec3 color; void main(){gl_FragColor=vec4(color,1.);}"}),s.length+r.length);h.name="Plancton nella corrente",h.frustumCulled=!1,i.add(h);let d=new we,p=new Yt;h.setColorAt(0,p),h.instanceMatrix.setUsage(Ne),h.instanceColor.setUsage(Ne);let g,x,m;return{reframe(f){x=Ma(f),m=ba(f),g=Tt(1,.825,f.portrait);for(let y of s)y.anchor=Re(f,...y.pose)},update(f,y){let b=0;for(let M of s){let{x:_,y:E,z:R}=M.anchor;if(Math.abs(E+M.h-f)>1.3*(27-R)+2.7)continue;let U=y*M.speed+M.phase,F=M.gain;if(d.position.set(_+.37*Math.sin(U*.51+E),E+M.h+.85*Math.cos(U*.34),R+.29*Math.sin(U*.76)),M.pose[0]===6){let O=(M.phase*32/ie+y*(.883+.286*M.speed))%32-16;F*=1-nt(10.21,16,Math.abs(O)),d.position.x+=O*m.dx,d.position.z+=O*m.dz}d.scale.setScalar(g*M.size),d.rotation.set(M.phase+U*.32,U*.97,U*.89),d.updateMatrix(),h.setMatrixAt(b,d.matrix),h.setColorAt(b++,p.setRGB(.25*F,.79*F,F))}let{x:v,y:S,z:w,radius:C}=x,I=1-nt(13,22,Math.abs(S-f));if(I>0)for(let M of r){let _=(M.start+y*M.rate/18)%1*18-9,E=y*.335+M.phase,R=M.gain*I*(1-nt(5.1,9,Math.abs(_)));d.position.set(v+C*(M.lateral+_*ya[0]+.052*Math.sin(E*.651+_*.18)),S+C*(M.height+_*ya[1]+.045*Math.sin(E)),w+C*(_*ya[2]+.025*Math.cos(E*.81))),d.scale.setScalar(g*M.size),d.rotation.set(M.phase+E*.595,E*1.352,E),d.updateMatrix(),h.setMatrixAt(b,d.matrix),h.setColorAt(b++,p.setRGB(.37*R,.77*R,R))}h.visible=(h.count=b)>0,b&&(h.instanceMatrix.needsUpdate=h.instanceColor.needsUpdate=!0)}}}function nd(i){let e=new jt,n=new Yt,s=new Je(new Gn(2,2),new Jt({transparent:!0,blending:ci,depthWrite:!1,vertexShader:`
      varying vec3 glow;
      varying vec2 delta;
      void main(){
        glow=instanceColor;
        delta=position.xy;
        gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);
      }
    `,fragmentShader:`
      varying vec3 glow;
      varying vec2 delta;
      void main(){
        float r=dot(delta,delta);
        float falloff=.29*exp2(-7.3*r)+.49*exp2(-41.*r)+.22*exp2(-198.*r);
        gl_FragColor=vec4(glow,falloff*(1.-smoothstep(.72,1.,r)));
      }
    `}),160);s.frustumCulled=!1,s.name="Diffusione locale",s.renderOrder=10,s.setColorAt(0,n),s.instanceColor.setUsage(Ne),s.instanceMatrix.setUsage(Ne),s.count=0,i.add(s);function r(o,a,c,l=1){l<=0||s.count>=160||(e.makeScale(a,a,1).setPosition(o),n.setRGB(...c).multiplyScalar(l),s.setMatrixAt(s.count,e),s.setColorAt(s.count++,n))}return{light:r,clear(){s.count=0},commit(){s.visible=s.count>0,s.visible&&(s.instanceMatrix.needsUpdate=s.instanceColor.needsUpdate=!0)}}}var L1=[[.94,8,-14],[.975,14,-16],[.783,21,-14],[.832,23,-12],[.896,25,-14],[.901,27,-11],[.988,32,-14],[.923,39,-17],[.962,41,-14],[1.01,46,-19],[.933,48,-17],[1.054,52,-18],[1.03,59,-14],[.873,62,-8],[.9,64,-12],[.896,65,-10],[.944,68,-11],[.993,74,-9],[1.057,79,-15],[1.072,82,-10],[.921,86,-7],[.81,88,-12],[.88,91,-17],[1.045,94,-13],[1.08,101,-11],[.953,108,-9],[1.06,113,-12],[1.099,123,-11],[.963,130,-10],[.747,137,-13]],D1=[[.886,8,-54],[.744,13,-59],[.835,19,-63],[.925,26,-72],[.858,35,-66],[.749,39,-55],[.733,46,-60],[.81,48,-63],[.757,53,-53],[.935,62,-64],[.746,73,-62],[.63,78,-57],[.875,86,-58],[.846,91,-61],[.719,94,-52],[.985,106,-57],[.639,119,-54],[.514,145,-59]],sd=(i,t,e)=>[-11.5+(i-.69)*1.2*(27-e),-t,e-28*nt(84,94,t)];function id(i,t,e){let n,s=[[0,0],[1.2,1.15],[2.92,1.68],[4.42,3.8],[5.16,1.32],[8.8,5],[16,8],[33,-15]];for(let r=0;r<e.length;r++){let[o,a,c]=e[r],[l,,u]=sd(o,a,c),h=s.map(([d,p],g)=>{let x=(26-c)/35,m=d*x*(.78+t()*.45);return[l+m,-a+(g?t()*2.9-1.6:0),u+p*x+(g?t()-.5:0)]});if(n)for(let d=1;d<h.length;d++){let p=y=>[.5+.45*t(),.075+(y===1?.4:.23)*t(),y===1?.9:.2],[g,x,m,f]=[n[d-1],n[d],h[d],h[d-1]];t()>.36?i.quad(g,x,m,f,p(d),p(d)):i.quad(x,m,f,g,p(d),p(d))}n=h}}function U1(i,t,e,n,s,r,o,a,c,l=1){let[u,h,d]=sd(n,s,r),p=(L,z,N)=>[u+o*L+z*c,h-z*a,d+o*N],g=p(-.78,-.13,-.25),x=p(-.38,.13,.4),m=p(.71,-.26,.79),f=p(-.13,.37,.57),y=p(.42,.42,.41),b=p(.85,.21,-.57),v=p(.27,.066,.84),S=p(-.04,.68,.481),w=p(-.16,-.058,.42),C=p(0,1,.34),I=[.9,.8*l,1],M=[.76,.36*l,.94],_=[.75,.19,.3],E=[.51,.11,.21];if(i.tri(g,x,w,I).tri(x,w,m,M).tri(g,w,m,M).tri(g,f,x,M).tri(x,v,m,I).tri(x,f,v,M).tri(f,y,v,_).tri(m,y,v,M).tri(m,y,b,E).tri(g,f,S,I,M,_).tri(f,y,S,_).tri(g,S,C,M,_,_).tri(S,y,C,E).tri(y,b,C,_).tri(b,g,C,E).tri(b,g,m,E),s<48||o<3||r<-50||r===-41)return;let R=s>119,U=ft(...S),F=ft(...f),O=3+Math.floor(e()*6);for(let L=0;L<O;L++){let z=U.clone().lerp(F,e()**1.4);z.z+=.02;let N=.045+e()**3*.53,Y=z.clone().addScaledVector(ft(-.8,e()-.6,.62),N),j=e()**2*.52+.21;i.rod(z.toArray(),Y.toArray(),N*.22,0,[j,R?1:0,2],5),t.push({base:Y,length:N,strength:j,hot:R,point:ft()})}}function F1(i){return new Jt({uniforms:{...i,span:{value:1.2}},side:de,vertexShader:`
      uniform float span,portrait;
      attribute vec3 pigment;
      varying vec3 world, albedo;
      void main(){
        albedo=pigment;
        vec3 p=position;
        p.x=mix(-11.5,-10.,portrait)+span*((p.x+11.5)/1.2+portrait*.19*(27.-p.z));
        float inner=1.-smoothstep(28.,38.,-p.y);
        p.x+=portrait*inner*10.1*smoothstep(-12.,-7.9,p.x);
        p.y-=portrait*(13.-4.*smoothstep(68.,120.,-p.y))*smoothstep(6.,31.,-p.y);
        world=p;
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }
    `,fragmentShader:`
      ${Ln}
      varying vec3 world, albedo;
      void main(){
        vec2 uv=screenUV();
        vec3 water=column(uv);
        float depth=-cameraPosition.y;
        vec3 view=cameraPosition-world;
        float range=length(view);
        vec3 n=normalize(cross(dFdx(world),dFdy(world)));
        float slant=clamp(dot(n,transmitted),0.,1.);
        float rim=pow(1.-clamp(dot(normalize(view),n),0.,1.),4.);
        float key=slant*albedo.r;
        float glint=albedo.g*(.26+.76*key)+.19*rim;
        float blue=smoothstep(.44,.9,uv.x);
        vec3 light=vec3(.01,.56,.98)*exp(-.039*max(0.,-world.y-26.));
        light+=vec3(.023,.126,.251);
        float wedge=1.-smoothstep(42.,107.,range);
        vec3 c=water*(.14+.24*key)+light*(glint+.13*key*albedo.b)*(.28+.86*blue);
        c+=vec3(.013,.18,.24)*exp(-abs(world.y+26.)*.067)*blue*albedo.g;
        c+=vec3(.033,.48,.77)*exp(-abs(world.y+64.)*.24)*(glint+.123*key)*blue;
        c+=vec3(.012,.311,.726)*exp(-abs(world.y+45.)*.211)*glint*blue;
        // Blue light grazes the knife edges. Submerged fractures pick up
        // narrow caustics and, deeper, light scattered by the luminous colony.
        float shoal=exp(-abs(world.y+24.)*.115);
        float glimmer=sin(world.z*.75+world.x*1.67+seconds*.39)*.5+
                 sin(world.y*2.15+sin(world.x+seconds*.26)*1.58+seconds*.44);
        c+=vec3(.05,.46,.39)*(exp(-abs(glimmer)*8.)*.46+.29)*shoal*glint;
        c+=vec3(.01,.12,.17)*(key+rim)*blue*shoal;
        c+=vec3(.01,.155,.282)*(glint+key*.23)*exp(-abs(world.y+85.)*.107);
        c+=vec3(.01,.089,.147)*(.4+key)*exp(-abs(world.y+113.)*.094)*blue;
        c*=.79+.18*albedo.b;
        // Ambient extinction is evaluated against the column on the same ray.
        float T=exp(-.024*max(0.,range-15.))*(.5+.5*wedge);
        T*=smoothstep(7.,20.,depth)*(.51+.49*blue);
        // The far buttress falls away beyond the manta's swimming lane.
        float sound=depth-portrait*13.;
        T*=1.-.69*smoothstep(38.,50.,sound)*(1.-smoothstep(52.,65.,sound));
        T*=mix(.69,.85,smoothstep(29.,67.,depth))*smoothstep(.59,.955,uv.x);
        if(albedo.b>1.5){
          vec3 mineral=mix(vec3(.016,.68,.99),vec3(.98,.44,.079),albedo.g);
          c=mineral*albedo.r*(.36+.84*key);
        }
        // Last traces of reflected sunlight, then only very dim returns
        // from the bell and the submerged source below the machines.
        float day=daylight(waterDepth(depth));
        c*=.948+.277*inBeam(world)*slant;
        vec3 local=lightOnSpeck(world)*glint*1.67;
        local+=vec3(.039,.008,.003)*max(0.,-n.y)*emission.z*localPower(world,deepLight);
        c=mix(water+local,c,day);
        gl_FragColor=vec4(mix(water,c,T)+dither(),1.);
      }
    `})}function rd(i,t,e,n){let s=We(e+179),r=F1(t),o=new Ee;id(o,s,D1),id(o,s,L1);let a=[[.84,21.41,-11,3.8,4.9,1.91],[.89,22.94,-8.6,2.18,7.41,.03],[.859,22.65,-9.68,1.69,5.36,.33],[.912,21.08,-7.72,2.86,5.98,-.41],[.969,21.46,-6,4.4,9,-1.21],[.994,23.5,-7,4.8,11,.4],[.999,40.5,-15,3.7,7.65,1.42],[.993,44.1,-13,3.5,6.65,-.92],[.892,62.59,-10,4.93,8.01,.71],[.866,62.88,-8.6,2.96,4.84,-.51],[.959,62.61,-6.53,4.36,12.41,-1.7],[.981,63.74,-3.19,2.89,6.72,-.63],[.674,81,-45,6.4,12.21,.38,.54],[.728,82,-41,5,8,1,.62],[.927,132,-17,7.17,-17.86,1.71],[.879,133,-13,5.28,-10.73,-1.62],[.713,135,-22,4.83,-7.76,-.62],[1.096,38.94,14,2.5,3.71,-1.38,.53],[1.127,37.14,16,2.89,3.92,-.13,.44],[1.088,83.17,11,2.03,4.81,-.99,.53],[1.104,81.29,14,2.3,3.87,-.57,.14]],c=[];for(let u of a)U1(o,c,s,...u);let l=o.mesh(i,r,"Pareti della fossa");return l.frustumCulled=!1,{reframe(u){let{portrait:h}=u,d=u.aspect*u.gate[3]*Tt(1,.925,h);r.uniforms.span.value=d;for(let{point:p,base:{x:g,y:x,z:m}}of c)p.set(Tt(-11.5,-10,h)+d*((g+11.5)/1.2+h*.19*(27-m)),x-h*(13-4*nt(68,120,-x)),m+.13)},update(u,h){if(l.visible=u<-7,u>-24)return;let d=1-nt(52,74,-u-11*t.portrait.value);if(d)for(let{point:p,length:g,strength:x,hot:m}of c){if(Math.abs(u-p.y)>.86*(28-p.z))continue;let f=d*(.27+.056*Math.cos(h*.56+p.y*1.3))*x;n.light(p,.46+g*3.7,m?[.98,.25,.03]:[.017,.65,1],f)}}}}function N1(i,t){let e=We(i),n=new He,s=[],r=[],o=t?94:126,a=t?7:62;for(let c=0;c<=a;c++)for(let l=0;l<=o;l++){let u=(l+e()*.63)/o*2-1,h=(c+(c===0||c===a?0:e()*.58-.29))/a;t?s.push(39*u+12*u**5,-.422*h,7.72+3.45*h-.54*h*h):s.push(u*33+44*u**5,0,35-50*h-62*h**6);let d=c*(o+1)+l;if(l&&c){let p=d-o-2,g=p+1,x=d,m=d-1;e()<.5?r.push(p,g,x,x,m,p):r.push(g,x,m,m,p,g)}}return n.setAttribute("position",new ce(s,3)),n.setIndex(r),n}var od=4.79,O1=`
varying vec3 pointW;
varying float height, surge;
uniform float seconds;

float swellAt(vec3 p,float t){
  return ${xu};
}
void main(){
  vec3 p=position;
  float t=seconds;
  height=-p.y/.422;
  float swell=swellAt(p,t);
  #ifdef LIP
    p.y+=swell*(.48+height*.48)+.032;
    p.z+=.11*sin(p.x*3.+t)+.146*cos(p.x*2.7-t*.88);
  #else
    p.y+=swell;
  #endif
  p.x+=.028*sin(p.z*2.+.72*t);
  pointW=p;
  // Sample the SAME moving sea, close to the glass of the observation
  // dome. The visible wave farther out on the grid obscures the outside
  // air when this ray passes into the submerged part of the window.
  vec3 port=cameraPosition+normalize(p-cameraPosition)*${od};
  surge=swellAt(port,t);
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`,B1=`
${Yn}
${cr}
varying vec3 pointW;
varying float height, surge;
uniform sampler2D transmission;
void main(){
  vec3 eye=cameraPosition-pointW;
  vec3 v=normalize(eye);
  vec3 n=normalize(cross(dFdx(pointW),dFdy(pointW)));
  // A small capillary wave rides on each triangular swell. It changes
  // where the ice is sampled, independently of the position of the lip.
  vec2 ripples=vec2(sin(dot(pointW.xz,vec2(4.28,5.55))+seconds*1.41),
                    cos(dot(pointW.xz,vec2(-2.87,8.813))-seconds*1.633));
  n.xz+=ripples*.023;
  n=normalize(n);
  float cosI=abs(dot(v,n));
  float fresnel=.022+.978*pow(1.-cosI,5.);
  vec3 transmissionDir=refract(-v,n,.752);
  vec3 reflected=reflect(-v,n);
  float dist=length(eye);
  float dome=${od};
  float level=surge*.82-cameraPosition.y+v.y*dome;
  float entering=smoothstep(.05,.46,-cameraPosition.y);
  float under=entering*smoothstep(-.226,.398,level);
  float meniscus=entering*exp(-abs(level-.064)*7.94);
  vec2 uv=screenUV();
  float sunward=exp(-square((uv.x-sun.x+.136)*2.34));
  float flecks=reflected.y;
  float glitter=smoothstep(.016,.257,flecks);
  float sheen=pow(max(0.,dot(reflected,normalize(vec3(.16,.18,-1.)))),92.);
  sheen+=.71*pow(max(0.,dot(reflected,incident)),48.);
  vec2 bend=vec2(n.x*.041,(transmissionDir.y+.59)*.024);
  bend+=ripples*.0023;
  bend*=mix(1.,.37,smoothstep(.0,.56,under));
  bend+=meniscus*(n.xz*vec2(.061,.039)+vec2(.0,.036));
  vec3 through=texture2D(transmission,clamp(gl_FragCoord.xy/pixels+bend,.001,.999)).rgb;
  vec3 c;
  float alpha;
  #ifdef LIP
    // Folded, bright leading edge and transmitted light on the underside.
    float facing=clamp(-.36+fresnel*1.53+.22*sheen,0.,1.05);
    float shallow=1.-smoothstep(.046,.22,cosI);
    float facet=.67*facing+.26*shallow+.07*sunward;
    float edge=1.-smoothstep(.0,.086+min(fwidth(height),.096),height);
    vec3 cyan=mix(vec3(.0,.303,.528),vec3(.0,.919,.952),facet);
    c=mix(through*vec3(.18,.978,.986),cyan,.884);
    c+=vec3(.008,.129,.135)*(sunward*.52+sheen);
    c+=vec3(.0,.093,.083)*(n.x-.095)*7.4*sunward;
    c+=vec3(.214,.246,.222)*pow(glitter,4.)*(sunward+.096);
    c=mix(c,vec3(.93,1.,1.),edge*(.29+.79*sunward));
    float crest=height-.236+sin(pointW.x*.96+seconds)*.142+.14*cos(.663*seconds+.43*pointW.x);
    float foam=exp(-65.*abs(crest))*(.52+.48*sin(pointW.x*1.25+.41*seconds));
    foam+=.11*pow(max(0.,dot(n,normalize(vec3(.146,.994,.12)))),75.);
    c+=vec3(.78,1.,1.)*foam*(.48+glitter)*sunward;
    alpha=(1.-smoothstep(.68,1.,height))*(1.-smoothstep(.07,2.52,-cameraPosition.y));
    alpha*=smoothstep(-.011,.001,uv.y-surface);
  #else
    float wet=uv.y-surface;
    // The projected width of the reflecting surface is greater on the
    // approach, where the camera can see down into the ice under the lip.
    float incline=smoothstep(.54,2.18,cameraPosition.y);
    float band=smoothstep(-.007-.08*incline,-.001-.024*incline,wet)
              *(1.-smoothstep(.002+.059*incline,.019+.109*incline,wet));
    float surf=1.-smoothstep(7.81,10.48,pointW.z);
    band*=surf;
    vec3 sky=mix(vec3(.014,.439,.757),vec3(.16,.791,.973),sunward);
    vec3 pool=mix(vec3(.00,.345,.593),vec3(.0,.807,.877),fresnel);
    pool=mix(pool,sky,clamp(.24*glitter+.21*incline,0.,1.));
    pool+=vec3(.64,.573,.494)*(pow(glitter,2.)+sheen)*(.06+.39*sunward);
    pool+=vec3(.0,.132,.093)*(glitter+sheen)*sunward;
    float reflectance=.37+.47*fresnel+.088*sheen;
    c=mix(through*vec3(.71,.95,1.),pool,reflectance);
    // In the dive, compressed sky and ice are visible in the flickering
    // opening. Foreshortening is entirely from the projected water grid.
    float focus=clamp(.43+dot(n.xz,vec2(-bearing*4.29,-pitchZ*7.08)),0.,1.);
    float caustic=pow(focus,4.);
    float path=smoothstep(24.,59.,dist);
    vec3 floorLight=mix(vec3(.0,.568,.815),vec3(.0,.926,.986),focus);
    floorLight+=vec3(.99,.48,.41)*caustic*(1.-.18*smoothstep(3.,9.,-cameraPosition.y));
    floorLight=mix(floorLight,vec3(.0,.732,.871),path);
    float core=exp(-square((uv.x-sun.x+.14)*4.3));
    floorLight+=vec3(.06,.23,.141)*core;
    floorLight=mix(vec3(.0,.665,.828),floorLight,.02+sunward*.94);
    vec3 ceiling=mix(through,floorLight,.38+.62*under);
    c=mix(c,ceiling,smoothstep(.0,.63,under));
    // The thin film near the contact line catches a moving reflection
    // of the sky before the face of the wave closes over the ray.
    c+=vec3(.11,.23,.162)*meniscus*(.29+focus*.85)*sunward;
    c+=vec3(.28,.35,.29)*pow(meniscus,3.)*glitter;
    float overhead=(1.-smoothstep(30.,65.,dist));
    float edgeLight=exp(-square((uv.y-.068)*5.82));
    overhead*=mix(1.,(.051+.394*core)*edgeLight,smoothstep(3.24,8.35,-cameraPosition.y));
    // The undulating overhang cuts off upward rays near the coast.
    // The radiance of the distant choppy surface falls away gradually
    // as floe and sky subtend nearly the same angle at the viewer.
    float cracked=5.629-.303*(pointW.x+6.6);
    float margin=max(pointW.z-clamp(cracked,.55,6.32),abs(pointW.x)-8.373);
    overhead*=mix(1.,.092+.908*smoothstep(-.5,4.52,margin),smoothstep(3.,7.,-cameraPosition.y));
    alpha=mix(band*(.94-.14*incline),overhead,clamp(under+.45*meniscus,0.,1.));
  #endif
  alpha*=smoothstep(.08,.33,dist)*(1.-smoothstep(10.,19.,-cameraPosition.y));
  gl_FragColor=vec4(c,alpha);
}`;function ad(i,t,e){let n={value:null},s=c=>{let l=new Te(N1(e,c),new Jt({defines:c?{LIP:1}:{},uniforms:{...t,transmission:n},side:de,transparent:!0,depthWrite:!1,forceSinglePass:!0,vertexShader:O1,fragmentShader:B1}));return l.renderOrder=c?4:3,l.name=c?"Frangente":"Pelo dell’acqua",i.add(l),l},r=s(!1),o=s(!0);function a(){n.value?.dispose(),n.value=null}return r.onBeforeRender=c=>{let{x:l,y:u}=t.pixels.value,h=n.value;if(!h||h.image.width!==l||h.image.height!==u){a();let d=new qs(l,u);d.minFilter=d.magFilter=Ze,n.value=d}c.copyFramebufferToTexture(n.value)},{update(c){c<-25&&n.value&&a(),r.visible=c>-19&&t.surface.value<1.035,o.visible=r.visible&&c>-4.2},dispose:a}}function o3(i,{seed:t=7682,capture:e=!1}={}){let n=new da({canvas:i,antialias:!0,alpha:!1,preserveDrawingBuffer:e,powerPreference:"high-performance"}),s=new ke(38,1,.08,182),r=new Ws,o=bu(),a=Su(r,o);Zu().mesh(r,wu(o),"Iceberg");let c=Ku(r,o),l=Ju(r),u=ad(r,o,t),h=nd(r),d=uu(o),p=rd(r,o,t,h),g=td(r,o,t),x=ed(r,o,t),m=ju(r,o,t),f=[Wu(r,o,t),$c(r,o,t),$c(r,o,t,!0),Eu(r,o,t),Gu(r,o,h),Ou(r,o,h,t),Fu(r,o,h),Uu(r,o,h),Pu(r,o,h)],y=new Ci,b=new jt,v=new hn,S=(L,z)=>y.intersectsSphere(v.set(L,z)),w,C,I,M,_=0,E=0;function R(L){if(!Number.isInteger(L)||!xl[L])return;_=L;let[z,N]=vl(C,I,M,_,e),Y=o.pixels.value;(Y.x!==z||Y.y!==N)&&(u.dispose(),n.setSize(z,N,!1),n.getDrawingBufferSize(Y))}function U(L,z,N,Y=0,j=0,Z=_){if(!(!L||!z)){if(w?.aspect!==L/z||C!==L||w.inset!==Y||w.bottomInset!==j){w=cu(L/z,L,Y,j),p.reframe(w),d.reframe(w),m.reframe(w),x.reframe(w);for(let lt of f)lt.reframe(w)}C=L,I=z,M=N,R(Z)}}function F(L,z,N=!0,Y=1,j,Z=!0){o.editorial.value=Z?1:0;let{offsetX:lt,offsetY:At,aperture:Ot}=lu(s,w,L,z,Y,e?j:null);y.setFromProjectionMatrix(b.multiplyMatrices(s.projectionMatrix,s.matrixWorldInverse));let St=s.position.y,q=o.detail,$=_<2?1:_===2?.55:0,at=e?1:Math.min(1,Math.abs(z-E)*9);q.value=Tt(q.value,$,at),Math.abs(q.value-$)<.005&&(q.value=$),E=z,o.aperture.value=Ot,o.portrait.value=w.portrait,o.seconds.value=z,o.aspect.value=w.aspect,o.offset.value.set(lt,At),o.surface.value=At+St/((s.position.z-4.1)*Ot),o.sun.value.set(Tt(.762+.098*nt(0,8,-St),.656,w.portrait),1),l.visible=N&&St>-2.61,a(St,z,L,s),u.update(St,L),h.clear(),d.update(St,z),p.update(St,z),g(St,o.detail.value),m.update(St,z),x.update(St,z),c(z,w.portrait,St,w.aspect);for(let ht of f)ht.update(St,z,N,S);return h.commit(),n.render(r,s),n.info.render}function O(){let L=r.children.slice(),z=n.info.programs,N=[];function Y(){if(n.getContext().isContextLost()||z!==n.info.programs)return;if(N.some(Z=>Z.isReady?.()===!1)){requestAnimationFrame(Y);return}let j=z.length;for(;L.length&&z.length===j;)n.compile(L.shift(),s,r);N=z.slice(j),L.length&&requestAnimationFrame(Y)}requestAnimationFrame(Y)}return{draw:F,resize:U,renderer:n,scene:r,camera:s,quality:R,prepare:O,get tier(){return _}}}export{o3 as ocean};
