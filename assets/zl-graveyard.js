(function(){
var f=document.getElementById("gfilters");if(!f)return;
var $=function(i){return document.getElementById(i)};
var items=[].slice.call(document.querySelectorAll("#glist > li"));
var ids={q:"gq",state:"gstate","class":"gclass",outcome:"goutcome",topic:"gtopic",scope:"gscope"};
var keys=Object.keys(ids),total=items.length,timer=null,expanded=false;
function fromUrl(){
 var o={};if(!location.search)return o;
 location.search.slice(1).split("&").forEach(function(p){var kv=p.split("=");if(kv[0]){try{o[decodeURIComponent(kv[0])]=decodeURIComponent((kv[1]||"").replace(/\+/g," "))}catch(x){}}});
 return o}
var p=fromUrl();
keys.forEach(function(k){if(p[k]!=null){var el=$(ids[k]);el.value=p[k];if(el.tagName==="SELECT"&&el.value!==p[k])el.value=""}});
f.hidden=false;
function words(q){return q.toLowerCase().split(/\s+/).filter(Boolean)}
function apply(){
 var q=words($("gq").value),st=$("gstate").value,cl=$("gclass").value,oc=$("goutcome").value,tp=$("gtopic").value,sc=$("gscope").value,n=0;
 items.forEach(function(li){
  var t=li.getAttribute("data-text"),ok=(!st||li.getAttribute("data-state")===st)&&(!cl||li.getAttribute("data-class")===cl)&&(!oc||li.getAttribute("data-outcome")===oc)&&(!tp||li.getAttribute("data-topic")===tp)&&(!sc||li.getAttribute("data-scope")===sc);
  if(ok)for(var i=0;i<q.length;i++){if(t.indexOf(q[i])<0){ok=false;break}}
  li.hidden=!ok;if(ok)n++});
 clearTimeout(timer);
 timer=setTimeout(function(){$("gcount").textContent=n===total?(total+" records listed."):(n===0?"No records match. Clear the filters to list all "+total+" records.":"Showing "+n+" of "+total+" records.")},250);
 var qs=[];keys.forEach(function(k){var v=$(ids[k]).value;if(v)qs.push(encodeURIComponent(k)+"="+encodeURIComponent(v))});
 try{history.replaceState(null,"",qs.length?("?"+qs.join("&")+location.hash):(location.pathname+location.hash))}catch(x){}
}
keys.forEach(function(k){$(ids[k]).addEventListener(k==="q"?"input":"change",apply)});
$("greset").addEventListener("click",function(){keys.forEach(function(k){$(ids[k]).value=""});apply();$("gq").focus()});
$("gtoggle").addEventListener("click",function(){
 expanded=!expanded;
 items.forEach(function(li){if(!li.hidden)li.querySelector("details").open=expanded});
 this.textContent=expanded?"Collapse all":"Expand all";this.setAttribute("aria-pressed",expanded?"true":"false")});
if(location.hash.length>1){var t=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t&&t.parentNode&&t.parentNode.id==="glist"){t.hidden=false;t.querySelector("details").open=true}}
apply();
})();
