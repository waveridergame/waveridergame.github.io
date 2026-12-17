(function(){
  var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
  var store={get:function(k){try{return localStorage.getItem(k)}catch(e){return null}},set:function(k,v){try{localStorage.setItem(k,v)}catch(e){}}};

  // mobile menu
  $$('.menu-btn,.nav-mobile .close,.overlay').forEach(function(b){b.addEventListener('click',function(){document.body.classList.toggle('nav-open')})});

  // search (list comes from rs/js/games.js -> window.WR_GAMES)
  $$('.search').forEach(function(box){
    var input=$('input',box), res=$('.search-results',box);
    function run(){
      var q=input.value.trim().toLowerCase(); if(!q){res.classList.add('hidden');return}
      var hits=(window.WR_GAMES||[]).filter(function(g){return g.n.toLowerCase().indexOf(q)>-1}).slice(0,6);
      res.innerHTML=hits.length?hits.map(function(g){return '<a href="'+g.u+'"><img src="'+g.i+'" alt="'+g.n+'" width="36" height="36">'+g.n+'</a>'}).join(''):'<div class="none">No games found</div>';
      res.classList.remove('hidden');
    }
    input.addEventListener('input',run);
    box.addEventListener('submit',function(e){e.preventDefault();var a=$('a',res);if(a)location.href=a.href});
    document.addEventListener('click',function(e){if(!box.contains(e.target))res.classList.add('hidden')});
  });

  // play: swap the cover for the iframe
  var frame=$('.frame'), box=$('.game-box');
  function play(){
    if(!frame||$('iframe',frame))return;
    var f=document.createElement('iframe');
    f.src=frame.getAttribute('data-src'); f.title=frame.getAttribute('data-title')||'Game';
    f.allow='autoplay; fullscreen; gamepad'; f.setAttribute('allowfullscreen',''); f.setAttribute('scrolling','no');
    $('.start',frame).remove(); $('.blur',frame).remove(); frame.appendChild(f);
  }
  var pb=$('.play-btn'); if(pb)pb.addEventListener('click',play);

  // like / dislike (saved on this device only)
  var slug=box&&box.getAttribute('data-slug');
  var likeBtn=$('[data-act=like]'), disBtn=$('[data-act=dislike]');
  function paint(){var v=store.get('wr-vote-'+slug);if(likeBtn)likeBtn.classList.toggle('on',v==='1');if(disBtn)disBtn.classList.toggle('on',v==='-1')}
  [likeBtn,disBtn].forEach(function(b,i){if(!b)return;b.addEventListener('click',function(){var v=i?'-1':'1';store.set('wr-vote-'+slug,store.get('wr-vote-'+slug)===v?'0':v);paint()})});
  paint();

  // theater + fullscreen
  var th=$('[data-act=theater]'); if(th)th.addEventListener('click',function(){play();document.body.classList.toggle('theater')});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')document.body.classList.remove('theater')});
  var fs=$('[data-act=fullscreen]'); if(fs)fs.addEventListener('click',function(){
    play(); var el=frame; var rq=el.requestFullscreen||el.webkitRequestFullscreen; if(rq)rq.call(el); else document.body.classList.add('theater');
  });

  // back to top
  var tt=$('.to-top'); if(tt){addEventListener('scroll',function(){tt.classList.toggle('show',scrollY>500)},{passive:true});tt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
})();
