(function(){
var f=document.getElementById("filters");if(!f)return;
var $=function(i){return document.getElementById(i)};
var items=[].slice.call(document.querySelectorAll("#list > li"));
function uniq(k){var o={};items.forEach(function(li){var v=li.getAttribute("data-"+k);if(v)o[v]=1});return Object.keys(o).sort()}
function fill(id,vals){var s=$(id);vals.forEach(function(v){var o=document.createElement("option");o.value=v;o.textContent=v;s.appendChild(o)})}
fill("court",uniq("court"));fill("outcome",uniq("outcome"));fill("year",uniq("year").reverse());
f.hidden=false;
function apply(){
 var q=$("q").value.trim().toLowerCase(),c=$("court").value,o=$("outcome").value,y=$("year").value,n=0;
 items.forEach(function(li){
  var ok=(!c||li.getAttribute("data-court")===c)&&(!o||li.getAttribute("data-outcome")===o)&&(!y||li.getAttribute("data-year")===y)&&(!q||li.getAttribute("data-text").indexOf(q)>-1);
  li.hidden=!ok;if(ok)n++});
 $("count").textContent=n+" of "+items.length+" laws shown";
}
["q","court","outcome","year"].forEach(function(i){$(i).addEventListener(i==="q"?"input":"change",apply)});
$("reset").addEventListener("click",function(){$("q").value="";$("court").value="";$("outcome").value="";$("year").value="";apply();$("q").focus()});
apply();
})();
