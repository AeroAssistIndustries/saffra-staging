<?php
/* Saffra scan tracking. Protect this folder with a password in cPanel > Directory Privacy.
   The page refuses to load unless the web server has signed somebody in. */
header('X-Robots-Tag: noindex'); header('Cache-Control: no-store');
$user=$_SERVER['REMOTE_USER']??($_SERVER['PHP_AUTH_USER']??($_SERVER['REDIRECT_REMOTE_USER']??''));
if($user===''&&!getenv('SAFFRA_TRACK_LOCAL')){http_response_code(403);echo 'This page is locked. Turn on Directory Privacy for this folder in cPanel, then sign in.';exit;}
$dir=dirname(__DIR__); $key=(string)(@include $dir.'/secret.php'); $db=new PDO('sqlite:'.$dir.'/data/scans-'.substr(hash('sha256','db'.$key),0,16).'.sqlite'); $B=json_decode(@file_get_contents($dir.'/batches.json'),true)?:[];
$h=fn($s)=>htmlspecialchars((string)$s,ENT_QUOTES);
if(isset($_GET['csv'])){header('Content-Type: text/csv');header('Content-Disposition: attachment; filename="saffra-scans.csv"');$o=fopen('php://output','w');fputcsv($o,['time_utc','code','batch','genuine','visitor','country','region','device']);
  foreach($db->query('SELECT ts,code,batch,ok,visitor,country,region,device FROM scans ORDER BY ts DESC') as $r)fputcsv($o,[gmdate('Y-m-d H:i:s',$r['ts']),$r['code'],$r['batch'],$r['ok'],$r['visitor'],$r['country'],$r['region'],$r['device']]);exit;}
$one=fn($sql,$a=[])=>(function()use($db,$sql,$a){$q=$db->prepare($sql);$q->execute($a);return $q->fetchColumn();})();
$t=time(); $tot=$one('SELECT COUNT(*) FROM scans WHERE ok=1'); $jars=$one('SELECT COUNT(DISTINCT code) FROM scans WHERE ok=1'); $bad=$one('SELECT COUNT(*) FROM scans WHERE ok=0'); $wk=$one('SELECT COUNT(*) FROM scans WHERE ok=1 AND ts>?',[$t-604800]);
$issued=array_sum(array_column($B,'count'));
$sus=$db->query('SELECT code,batch,COUNT(*) n,COUNT(DISTINCT visitor) p,COUNT(DISTINCT country||region) pl,MIN(ts) f,MAX(ts) l FROM scans WHERE ok=1 GROUP BY code HAVING p>4 OR n>=12 ORDER BY p DESC,n DESC LIMIT 50')->fetchAll(PDO::FETCH_ASSOC);
$per=$db->query('SELECT batch,COUNT(*) n,COUNT(DISTINCT code) j FROM scans WHERE ok=1 GROUP BY batch')->fetchAll(PDO::FETCH_UNIQUE|PDO::FETCH_ASSOC);
$days=$db->query("SELECT strftime('%Y-%m-%d',ts,'unixepoch') d,COUNT(*) n FROM scans WHERE ok=1 AND ts>".($t-30*86400)." GROUP BY d")->fetchAll(PDO::FETCH_KEY_PAIR);
$places=$db->query("SELECT CASE WHEN country='' THEN 'Unknown' ELSE country||CASE WHEN region='' THEN '' ELSE '-'||region END END p,COUNT(*) n,COUNT(DISTINCT code) j FROM scans WHERE ok=1 GROUP BY p ORDER BY n DESC LIMIT 12")->fetchAll(PDO::FETCH_ASSOC);
$recent=$db->query('SELECT ts,code,ok,country,region,device FROM scans ORDER BY ts DESC LIMIT 40')->fetchAll(PDO::FETCH_ASSOC);
$max=max(1,...(array_values($days)?:[1]));
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Saffra scan tracking</title>
<style>:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#2a0919;color:#efe9f1;font:15px/1.5 "DM Sans",system-ui,sans-serif}
.w{max-width:1100px;margin:0 auto;padding:26px 18px 60px}h1{font:500 30px/1.1 "Bodoni Moda",Georgia,serif;margin:0 0 4px}h2{font:500 20px/1.2 "Bodoni Moda",Georgia,serif;margin:34px 0 12px}
.sub{color:#c5b9c9;margin:0 0 22px}.k{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}.k div{background:#4c112d;border-radius:16px;padding:16px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}
.k b{display:block;font:500 30px/1 "Bodoni Moda",Georgia,serif}.k span{font-size:13px;color:#c5b9c9}.warn b{color:#ffb4a2}
table{width:100%;border-collapse:collapse;font-size:14px}th{text-align:left;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:#D5B5D8;padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.18)}
td{padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.08);white-space:nowrap}.box{background:#3a0d24;border-radius:16px;padding:6px 8px;overflow-x:auto}
.bars{display:flex;align-items:flex-end;gap:3px;height:120px;background:#3a0d24;border-radius:16px;padding:14px}.bars i{flex:1;background:linear-gradient(#D5B5D8,#A7C9CC);border-radius:3px 3px 0 0;min-height:2px}
a{color:#A7C9CC}.tag{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;background:#5a2440}.tag.no{background:#7a2a2a}code{font:13px ui-monospace,monospace}</style></head><body><div class="w">
<h1>Scan tracking</h1><p class="sub">Every time someone scans the seal on a jar, it lands here. Signed in as <?=$h($user?:'local test')?>. <a href="?csv=1">Download all scans (CSV)</a></p>
<div class="k"><div><b><?=number_format($issued)?></b><span>codes issued</span></div><div><b><?=number_format($jars)?></b><span>jars scanned at least once</span></div><div><b><?=number_format($tot)?></b><span>genuine scans, all time</span></div><div><b><?=number_format($wk)?></b><span>genuine scans, last 7 days</span></div><div class="warn"><b><?=count($sus)?></b><span>codes to look at</span></div><div class="warn"><b><?=number_format($bad)?></b><span>checks of codes we never issued</span></div></div>
<h2>Last 30 days</h2><div class="bars" role="img" aria-label="Genuine scans per day for the last 30 days"><?php for($i=29;$i>=0;$i--){$d=gmdate('Y-m-d',$t-$i*86400);$n=$days[$d]??0;echo '<i title="'.$d.': '.$n.'" style="height:'.round($n/$max*100).'%"></i>';}?></div>
<h2>Codes to look at</h2><p class="sub">A code scanned by more than four different people, or twelve times or more, may have been copied onto fake jars.</p>
<div class="box"><table><tr><th>Code</th><th>Batch</th><th>Scans</th><th>People</th><th>Places</th><th>First</th><th>Last</th></tr><?php foreach($sus as $r)echo '<tr><td><code>'.$h($r['code']).'</code></td><td>'.$h($r['batch']).'</td><td>'.$r['n'].'</td><td>'.$r['p'].'</td><td>'.$r['pl'].'</td><td>'.gmdate('M j',$r['f']).'</td><td>'.gmdate('M j',$r['l']).'</td></tr>'; if(!$sus)echo '<tr><td colspan="7">Nothing to look at.</td></tr>';?></table></div>
<h2>Batches</h2><div class="box"><table><tr><th>Batch</th><th>Product</th><th>Lot</th><th>Best by</th><th>Codes issued</th><th>Jars scanned</th><th>Scans</th></tr><?php foreach($B as $id=>$b){$p=$per[$id]??['n'=>0,'j'=>0];echo '<tr><td><code>'.$h($id).'</code></td><td>For '.$h($b['product']).'</td><td>'.$h($b['lot']).'</td><td>'.$h($b['best_by']).'</td><td>'.number_format($b['count']).'</td><td>'.number_format($p['j']).' ('.($b['count']?round($p['j']/$b['count']*100,1):0).'%)</td><td>'.number_format($p['n']).'</td></tr>';}?></table></div>
<h2>Where</h2><p class="sub">Country and state come from the network (Cloudflare) when the site runs behind it. No street-level location and no IP addresses are stored.</p>
<div class="box"><table><tr><th>Place</th><th>Scans</th><th>Jars</th></tr><?php foreach($places as $r)echo '<tr><td>'.$h($r['p']).'</td><td>'.$r['n'].'</td><td>'.$r['j'].'</td></tr>';?></table></div>
<h2>Latest checks</h2><div class="box"><table><tr><th>Time (UTC)</th><th>Code</th><th>Result</th><th>Place</th><th>Device</th></tr><?php foreach($recent as $r)echo '<tr><td>'.gmdate('M j, H:i',$r['ts']).'</td><td><code>'.$h($r['code']).'</code></td><td><span class="tag'.($r['ok']?'':' no').'">'.($r['ok']?'Genuine':'Not ours').'</span></td><td>'.$h(trim($r['country'].' '.$r['region'])?:'Unknown').'</td><td>'.$h($r['device']).'</td></tr>';?></table></div>
</div></body></html>
