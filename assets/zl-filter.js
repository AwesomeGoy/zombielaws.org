(function(){
["home","states"].forEach(function(p){
 var box=document.getElementById(p+"-filter");if(!box)return;
 var q=document.getElementById(p+"-q"),out=document.getElementById(p+"-fcount");
 var rows=[].slice.call(document.querySelectorAll("#"+p+"-table tbody tr"));
 box.hidden=false;
 function apply(){
  var t=q.value.trim().toLowerCase(),n=0;
  rows.forEach(function(tr){var ok=!t||tr.getAttribute("data-name").indexOf(t)>-1;tr.hidden=!ok;if(ok)n++});
  out.textContent=t?(n+" of "+rows.length+" states match"):(rows.length+" states shown");
 }
 q.addEventListener("input",apply);apply();
});
})();
