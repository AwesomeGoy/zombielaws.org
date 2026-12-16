(function(){
var b=document.querySelector(".to-top");if(!b)return;
var body=document.body;
function upd(){if(window.pageYOffset>window.innerHeight){body.classList.add("totop-show")}else{body.classList.remove("totop-show")}}
body.classList.add("totop-js");
window.addEventListener("scroll",upd,{passive:true});window.addEventListener("resize",upd);upd();
b.addEventListener("click",function(){var t=document.getElementById("top");if(t){setTimeout(function(){t.focus({preventScroll:true})},0)}});
})();
