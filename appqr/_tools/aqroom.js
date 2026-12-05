/* AQRoom – phòng chơi cùng bạn bè qua link (kho chung {{API}}doc). Không chat, chỉ biệt danh + điểm.
   Dùng: AQRoom.init({app:'slug',title:'Tên game',color:'#hex',unit:'điểm',lower:false,fmt:function(s){return s},
                      start:function(seed){ chơi màn chung theo seed },menu:function(){ về menu game }});
   Trong game: AQRoom.on() → đang chơi ván phòng; AQRoom.seed(); AQRoom.report(diem) khi hết ván;
   AQRoom.open() mở bảng phòng (nút "Chơi cùng bạn bè" ở menu game). */
(function(){
var API='{{API}}',SELF='{{SELF}}',C=null,R=null,me=null,poll=null,busy=false,view='',msg='',myRound=0,playing=false,lastErr=0;
function $(id){return document.getElementById(id)}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function ls(k,v){try{if(v===undefined)return localStorage.getItem('aqr_'+k);if(v===null)localStorage.removeItem('aqr_'+k);else localStorage.setItem('aqr_'+k,v)}catch(e){return null}}
function rid(){return Math.random().toString(36).slice(2,10)}
function req(url,opt){opt=opt||{};opt.cache='no-store';var ctl=window.AbortController?new AbortController():null;if(ctl)opt.signal=ctl.signal;var to=setTimeout(function(){if(ctl)ctl.abort()},12000);
  return fetch(url,opt).then(function(r){clearTimeout(to);return r.json().catch(function(){return{}}).then(function(j){j=j||{};j._st=r.status;return j})},function(e){clearTimeout(to);throw e})}
function apiGet(id){return req(API+'doc/'+encodeURIComponent(id))}
function apiNew(data){return req(API+'doc',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({app:C.app,data:data})})}
function apiPut(data){return req(API+'doc/'+encodeURIComponent(R.id),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:R.key,ver:R.ver,data:data})})}
function clone(o){return JSON.parse(JSON.stringify(o))}
// áp fn lên bản mới nhất; 409 thì lấy bản máy chủ áp lại
function mutate(fn,n){n=n||0;var d=clone(R.data);fn(d);return apiPut(d).then(function(j){
  if(j&&j.ok){R.data=d;R.ver=j.ver;return true}
  if(j&&(j.conflict||j._st===409)&&j.data&&n<6){R.data=j.data;R.ver=j.ver;return mutate(fn,n+1)}
  throw new Error('put '+(j&&j._st))})}
function better(a,b){if(a==null)return b;if(b==null)return a;return C.lower?Math.min(a,b):Math.max(a,b)}
function fmt(s){return C.fmt?C.fmt(s):String(s)}
function ranked(d){var a=[];for(var k in d.p){var p=d.p[k];a.push({id:k,n:p.n,s:p.s,st:p.st,w:p.w||0,u:p.u||0,ft:p.ft||0})}
  a.sort(function(x,y){if(x.s!=null&&y.s==null)return-1;if(y.s!=null&&x.s==null)return 1;if(x.s!=null&&y.s!=null&&x.s!==y.s)return C.lower?x.s-y.s:y.s-x.s;if(x.s!=null&&y.s!=null)return x.ft-y.ft;return(y.st||0)-(x.st||0)});return a}
// ===== giao diện =====
function css(){if($('aqr-css'))return;var c=C.color||'#1c7ed6',s=document.createElement('style');s.id='aqr-css';
  s.textContent='#aqr{position:fixed;inset:0;z-index:2147483000;background:rgba(20,20,30,.6);display:flex;align-items:center;justify-content:center;padding:14px;font-family:"Be Vietnam Pro",system-ui,sans-serif}#aqr.h{display:none}'+
  '#aqr .bx{background:#fff;color:#222;border-radius:22px;width:100%;max-width:360px;max-height:100%;overflow:auto;padding:16px 14px;text-align:center;box-shadow:0 10px 40px rgba(0,0,0,.3)}'+
  '#aqr h2{margin:0 0 4px;font-size:22px;color:'+c+'}#aqr p{margin:6px 0;color:#666;font-size:14.5px;line-height:1.45}#aqr .cd{font-size:13px;color:#888;font-weight:700;letter-spacing:.5px}'+
  '#aqr input{width:100%;box-sizing:border-box;font:inherit;font-size:18px;padding:12px;border:2px solid #dee2e6;border-radius:14px;margin:8px 0 2px;text-align:center;outline:none}#aqr input:focus{border-color:'+c+'}'+
  '#aqr .b{display:block;width:100%;border:0;border-radius:16px;background:'+c+';color:#fff;font:inherit;font-size:18px;font-weight:800;padding:13px;margin-top:9px;cursor:pointer}#aqr .b.g{background:#2f9e44}'+
  '#aqr .s{display:block;width:100%;border:1.5px solid #dee2e6;background:#fff;color:#333;border-radius:14px;font:inherit;font-size:15px;font-weight:700;padding:11px;margin-top:8px;cursor:pointer}'+
  '#aqr .row{display:flex;gap:8px}#aqr .row .s{flex:1}'+
  '#aqr ol{list-style:none;padding:0;margin:10px 0;text-align:left}#aqr li{display:flex;align-items:center;gap:8px;padding:9px 10px;border-radius:12px;margin-bottom:5px;background:#f8f9fa;font-size:16px}'+
  '#aqr li.me{background:#fff3bf;outline:2px solid #fcc419}#aqr li .r{width:26px;font-weight:800;color:#888;text-align:center}#aqr li .n{flex:1;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#aqr li .v{font-weight:800;color:'+c+';white-space:nowrap}#aqr li .w{font-size:12px;color:#e67700;font-weight:800}'+
  '#aqr .st{font-size:12.5px;color:#888;font-weight:700;white-space:nowrap}#aqr .note{font-size:12.5px;color:#999;margin-top:8px}#aqr .msg{background:#e7f5ff;color:#1864ab;border-radius:12px;padding:8px;font-weight:700;font-size:14.5px;margin:6px 0}#aqr .err{background:#fff5f5;color:#c92a2a}';
  document.head.appendChild(s);var o=document.createElement('div');o.id='aqr';o.className='h';o.innerHTML='<div class="bx" id="aqr-bx"></div>';document.body.appendChild(o);
  o.addEventListener('click',function(e){if(e.target===o&&view!=='join')hide()})}
function show(h){css();$('aqr-bx').innerHTML=h;$('aqr').className=''}
function hide(){if($('aqr'))$('aqr').className='h';view='';stopPoll()}
function nameBox(){return'<input id="aqr-nm" maxlength="16" placeholder="Biệt danh của bạn" value="'+esc(ls('name')||'')+'">'}
function getName(){var e=$('aqr-nm'),n=(e&&e.value||'').replace(/[<>]/g,'').replace(/\s+/g,' ').trim().slice(0,16);if(!n){if(e){e.focus();e.style.borderColor='#fa5252'}return null}ls('name',n);return n}
function vCreate(){view='create';show('<h2>👥 Chơi cùng bạn bè</h2><p>Tạo phòng rồi gửi link cho bạn bè qua Zalo. Mọi người chơi <b>cùng một màn</b>, bảng xếp hạng tự cập nhật – ai cao điểm nhất thắng.</p>'+nameBox()+'<button class="b" id="aqr-mk">Tạo phòng</button><button class="s" id="aqr-x">Đóng</button><p class="note">Chỉ hiện biệt danh và điểm, không có trò chuyện. Ai có link mới vào được phòng.</p>');
  $('aqr-x').onclick=hide;$('aqr-mk').onclick=function(){var n=getName();if(!n||busy)return;busy=true;this.textContent='Đang tạo…';
    var pid=rid(),d={t:'aqroom',r:1,seed:(Math.random()*4294967295)>>>0,at:Date.now(),p:{}};d.p[pid]={n:n,s:null,st:0,u:Date.now(),w:0};
    apiNew(d).then(function(j){busy=false;if(!j||!j.ok||!j.id){vErr('Không tạo được phòng. Kiểm tra mạng rồi thử lại.');return}
      R={id:j.id,key:j.key,ver:j.ver||1,data:d};me=pid;saveRoom();setHash();msg='Phòng đã tạo! Bấm “Mời bạn” để gửi link.';vLobby()},function(){busy=false;vErr('Mất mạng – chưa tạo được phòng.')})}}
function vErr(t){view='err';show('<h2>👥 Chơi cùng bạn bè</h2><div class="msg err">'+esc(t)+'</div><button class="b" id="aqr-rt">Thử lại</button><button class="s" id="aqr-x">Đóng</button>');$('aqr-x').onclick=function(){hide()};$('aqr-rt').onclick=function(){if(R)vLobby();else if(pendingJoin)joinFlow(pendingJoin);else vCreate()}}
function saveRoom(){ls('room_'+C.app,JSON.stringify({id:R.id,key:R.key,me:me}))}
function setHash(){try{history.replaceState(null,'',location.pathname+location.search+'#phong='+R.id+'.'+R.key)}catch(e){location.hash='phong='+R.id+'.'+R.key}}
function link(){return SELF+'#phong='+R.id+'.'+R.key}
function share(){var t='👥 Vào phòng chơi '+C.title+' với mình nhé! Cùng một màn, xem ai cao điểm hơn:\n'+link();
  if(window.NTApp&&NTApp.share){NTApp.share(t);return}if(navigator.share){navigator.share({text:t}).catch(function(){});return}
  try{navigator.clipboard.writeText(t).then(function(){msg='Đã chép link – dán vào Zalo gửi bạn bè nhé!';vLobby()},function(){prompt('Chép link này gửi bạn bè:',link())})}catch(e){prompt('Chép link này gửi bạn bè:',link())}}
function vLobby(){view='lobby';var d=R.data,p=d.p[me]||{},a=ranked(d),mine=-1;a.forEach(function(x,i){if(x.id===me)mine=i});
  var h='<h2>👥 Phòng chơi · Ván '+d.r+'</h2><div class="cd">'+esc(C.title)+' · mã '+esc(R.id)+'</div>';
  if(msg)h+='<div class="msg">'+esc(msg)+'</div>';msg='';
  h+='<ol>'+a.map(function(x,i){var stt=x.s!=null?'<span class="v">'+esc(fmt(x.s))+'</span>':(x.st===1&&Date.now()-x.u<10*60e3?'<span class="st">đang chơi…</span>':'<span class="st">chưa chơi</span>');
    return'<li class="'+(x.id===me?'me':'')+'"><span class="r">'+(x.s!=null?(i===0?'🥇':i===1?'🥈':i===2?'🥉':i+1):'·')+'</span><span class="n">'+esc(x.n)+(x.id===me?' (bạn)':'')+(x.w?' <span class="w">🏆'+x.w+'</span>':'')+'</span>'+stt+'</li>'}).join('')+'</ol>';
  if(a.length<2)h+='<p>Phòng mới có mình bạn. Mời bạn bè vào cùng chơi nhé!</p>';
  h+='<button class="b g" id="aqr-pl">'+(p.s!=null?'▶ Chơi lại (giữ điểm cao nhất)':'▶ Chơi ván này')+'</button><button class="b" id="aqr-sh">📤 Mời bạn vào phòng</button>';
  h+='<div class="row"><button class="s" id="aqr-nr">🔄 Ván mới</button><button class="s" id="aqr-lv">Rời phòng</button></div><button class="s" id="aqr-x">Để sau</button><p class="note">Bảng tự cập nhật. Mọi người chơi cùng một màn; mỗi người tính lần cao nhất trong ván.</p>';
  show(h);$('aqr-pl').onclick=play;$('aqr-sh').onclick=share;$('aqr-x').onclick=hide;
  $('aqr-nr').onclick=function(){if(!confirm('Bắt đầu ván mới cho cả phòng? Điểm ván này sẽ chốt, ai nhất được 1 cúp 🏆.'))return;newRound()};
  $('aqr-lv').onclick=function(){if(!confirm('Rời phòng này?'))return;ls('room_'+C.app,null);R=null;me=null;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}hide();if(C.menu)C.menu()};
  startPoll()}
function newRound(){mutate(function(d){var a=ranked(d);if(a.length&&a[0].s!=null){var w=d.p[a[0].id];w.w=(w.w||0)+1}d.r++;d.seed=(Math.random()*4294967295)>>>0;for(var k in d.p){d.p[k].s=null;d.p[k].st=0;d.p[k].ft=0}}).then(function(){msg='Đã sang ván '+R.data.r+' – màn mới cho cả phòng!';vLobby()},function(){msg='Mất mạng, chưa đổi được ván.';vLobby()})}
function play(){if(!R)return;myRound=R.data.r;playing=true;var seed=R.data.seed;hide();
  mutate(function(d){if(d.p[me]){d.p[me].st=d.p[me].s!=null?2:1;d.p[me].u=Date.now()}}).catch(function(){});
  try{C.start(seed)}catch(e){console.error(e)}}
function report(score){if(!R||!playing){return}playing=false;var round=myRound;score=Math.round(score*100)/100;
  if(R.data.r!==round){}
  mutate(function(d){var p=d.p[me];if(!p)return;if(d.r!==round)return;var nb=better(p.s,score);if(nb!==p.s){p.s=nb;p.ft=Date.now()}p.st=2;p.u=Date.now()}).then(function(){
    if(R.data.r!==round)msg='Phòng đã sang ván mới trong lúc bạn chơi – điểm ván cũ không tính. Chơi ván mới nhé!';
    else{var a=ranked(R.data),i=0;a.forEach(function(x,k){if(x.id===me)i=k});msg='Lần này: '+fmt(score)+' · bạn đang hạng '+(i+1)+'/'+a.length}
    vLobby()},function(){msg='Lần này: '+fmt(score)+' – mất mạng, chưa gửi được điểm. Bấm “Chơi lại” khi có mạng.';vLobby()})}
function refresh(){if(!R||busy)return;apiGet(R.id).then(function(j){if(j&&j.ok&&j.data&&j.data.p){R.data=j.data;R.ver=j.ver;if(view==='lobby'){var bx=$('aqr-bx'),st=bx?bx.scrollTop:0;vLobby();if(bx)bx.scrollTop=st}}},function(){})}
function startPoll(){stopPoll();poll=setInterval(function(){if(!document.hidden)refresh()},3500)}
function stopPoll(){if(poll){clearInterval(poll);poll=null}}
var pendingJoin=null;
function joinFlow(h){pendingJoin=h;var m=/^#?phong=([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)/.exec(h||'');if(!m)return false;var id=m[1],key=m[2];
  view='join';show('<h2>👥 Đang vào phòng…</h2><p>Chờ chút nhé.</p>');
  apiGet(id).then(function(j){if(!j||!j.ok||!j.data||j.data.t!=='aqroom'||(j.app&&j.app!==C.app)){vErr('Không tìm thấy phòng này. Link có thể bị thiếu chữ.');return}
    R={id:id,key:key,ver:j.ver,data:j.data};var sv=null;try{sv=JSON.parse(ls('room_'+C.app)||'null')}catch(e){}
    if(sv&&sv.id===id&&j.data.p[sv.me]){me=sv.me;saveRoom();pendingJoin=null;vLobby();return}
    view='join';show('<h2>👥 Bạn được mời chơi '+esc(C.title)+'</h2><p>Phòng đang có '+Object.keys(j.data.p).length+' người. Nhập biệt danh để vào phòng.</p>'+nameBox()+'<button class="b" id="aqr-jn">Vào phòng</button><button class="s" id="aqr-x">Không, chơi một mình</button>');
    $('aqr-x').onclick=function(){R=null;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}hide()};
    $('aqr-jn').onclick=function(){var n=getName();if(!n||busy)return;if(Object.keys(R.data.p).length>=30){vErr('Phòng đã đủ 30 người.');return}busy=true;var pid=rid();
      mutate(function(d){d.p[pid]={n:n,s:null,st:0,u:Date.now(),w:0}}).then(function(){busy=false;me=pid;saveRoom();pendingJoin=null;msg='Đã vào phòng! Bấm “Chơi ván này” để bắt đầu.';vLobby()},function(){busy=false;vErr('Mất mạng – chưa vào được phòng.')})}},
    function(){vErr('Mất mạng – chưa mở được phòng.')});return true}
window.AQRoom={
  init:function(cfg){C=cfg;var h=location.hash;if(/^#phong=/.test(h)){setTimeout(function(){joinFlow(h)},300)}else{var sv=null;try{sv=JSON.parse(ls('room_'+C.app)||'null')}catch(e){}if(sv&&sv.id){R={id:sv.id,key:sv.key,ver:0,data:{r:1,p:{}}};me=sv.me;apiGet(sv.id).then(function(j){if(j&&j.ok&&j.data&&j.data.p&&j.data.p[me]){R.data=j.data;R.ver=j.ver}else{R=null;ls('room_'+C.app,null)}},function(){})}}
    window.addEventListener('hashchange',function(){if(/^#phong=/.test(location.hash)&&(!R||location.hash.indexOf(R.id)<0))joinFlow(location.hash)})},
  open:function(){if(R&&R.data&&R.data.p&&R.data.p[me]){refresh();vLobby()}else vCreate()},
  on:function(){return!!(R&&playing)},
  seed:function(){return R?R.data.seed:0},
  round:function(){return R?R.data.r:0},
  report:report,
  cancel:function(){playing=false},
  inRoom:function(){return!!(R&&me)},
  label:function(){return R?'Phòng · ván '+R.data.r:''}
};
})();
