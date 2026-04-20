window={}
function get_m(np){
    p=Math.min(5,Math.max(1,np));
    var d={page:p,pageSize:10,kw:'',m:btoa("yuanrenxue" + p)};
    return d.m
}

