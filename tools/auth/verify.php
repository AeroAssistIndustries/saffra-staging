<?php
/* Saffra authenticity check.  GET verify.php?c=CODE  ->  JSON
   Needs next to it: secret.php, batches.json, and a writable data/ folder (blocked from the web by data/.htaccess). */
header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); header('X-Robots-Tag: noindex');
const A='0123456789ABCDEFGHJKMNPQRSTVWXYZ';
function b32($n,$len){$s='';for($i=0;$i<$len;$i++){$s=A[$n&31].$s;$n>>=5;}return $s;}
function out($a){echo json_encode($a);exit;}
$dir=__DIR__; $c=strtoupper(trim($_GET['c']??'')); $c=strtr($c,['O'=>'0','I'=>'1','L'=>'1',' '=>'']);
$ip=$_SERVER['HTTP_CF_CONNECTING_IP']??($_SERVER['REMOTE_ADDR']??''); $key=(string)(@include $dir.'/secret.php');
if($key===''||$key==='1'){http_response_code(503);out(['status'=>'setup']);}
$db=new PDO('sqlite:'.$dir.'/data/scans-'.substr(hash('sha256','db'.$key),0,16).'.sqlite'); $db->setAttribute(PDO::ATTR_ERRMODE,PDO::ERRMODE_EXCEPTION);
$db->exec('CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY,code TEXT,batch TEXT,ok INTEGER,ts INTEGER,visitor TEXT,country TEXT,region TEXT,lang TEXT,device TEXT);CREATE INDEX IF NOT EXISTS s_code ON scans(code);CREATE INDEX IF NOT EXISTS s_ts ON scans(ts);');

$visitor=substr(hash_hmac('sha256',$ip.'|'.($_SERVER['HTTP_USER_AGENT']??''),$key),0,16);   // no raw IP is kept
$ua=$_SERVER['HTTP_USER_AGENT']??''; $device=preg_match('/iPhone|iPad/',$ua)?'iPhone':(preg_match('/Android/',$ua)?'Android':'Computer');
$country=$_SERVER['HTTP_CF_IPCOUNTRY']??''; $region=$_SERVER['HTTP_CF_REGION_CODE']??''; $lang=substr($_SERVER['HTTP_ACCEPT_LANGUAGE']??'',0,5);
$now=time();
// slow down guessing: 30 checks per visitor per 10 minutes
$q=$db->prepare('SELECT COUNT(*) FROM scans WHERE visitor=? AND ts>?');$q->execute([$visitor,$now-600]);
if($q->fetchColumn()>=30){http_response_code(429);out(['status'=>'slow','message'=>'Too many checks. Try again in a few minutes.']);}
$log=function($code,$batch,$ok)use($db,$now,$visitor,$country,$region,$lang,$device){$db->prepare('INSERT INTO scans(code,batch,ok,ts,visitor,country,region,lang,device) VALUES(?,?,?,?,?,?,?,?,?)')->execute([$code,$batch,$ok,$now,$visitor,$country,$region,$lang,$device]);};
$ok=false; $batch='';
if(preg_match('/^([0-9A-HJKMNP-TV-Z]{3})-?([0-9A-HJKMNP-TV-Z]{5})-?([0-9A-HJKMNP-TV-Z]{6})$/',$c,$m)){
  $batch=$m[1]; $c=$m[1].'-'.$m[2].'-'.$m[3];
  $d=hash_hmac('sha256',$m[1].'-'.$m[2],$key,true); $n=unpack('N',substr($d,0,4))[1]>>2;
  $ok=hash_equals(b32($n,6),$m[3]);
}
$B=json_decode(@file_get_contents($dir.'/batches.json'),true)?:[];
$V=json_decode(@file_get_contents($dir.'/voids.json'),true)?:[];   // seals that were spoiled or never applied
if($ok&&in_array($c,$V,true)){ $log($c,$batch,0); out(['status'=>'void']); }
if(!$ok||!isset($B[$batch])){ $log(substr($c,0,20),'',0); out(['status'=>'unknown']); }
$q=$db->prepare('SELECT COUNT(*),MIN(ts),COUNT(DISTINCT visitor) FROM scans WHERE code=? AND ok=1');$q->execute([$c]);[$n,$first,$people]=$q->fetch(PDO::FETCH_NUM);
$q=$db->prepare('SELECT COUNT(*) FROM scans WHERE code=? AND ok=1 AND visitor=?');$q->execute([$c,$visitor]);$mine=(int)$q->fetchColumn();
$log($c,$batch,1); $b=$B[$batch];
// first scan, the same phone again, or a few people (a couple sharing a jar) is normal; many different people is not
$others=$people-($mine?1:0);
$flag=$n==0?'first':($others==0?'yours':($others<=3&&$n<12?'repeat':'many'));
out(['status'=>'genuine','flag'=>$flag,'code'=>$c,'product'=>$b['product'],'lot'=>$b['lot'],'best_by'=>$b['best_by'],'scans'=>$n+1,'first_scan'=>$first?gmdate('Y-m-d',$first):gmdate('Y-m-d',$now)]);
