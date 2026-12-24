#!/usr/bin/env python3
"""One-time patch: back to the square jar (slim version), seal on the back."""
import sys,re
P=sys.argv[1]; s=open(P).read(); assert 'seal-back.webp' not in s,'already applied'
def rep(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b)
def sub(pat,b):
    global s
    s,n=re.subn(pat,lambda m:b,s,count=1,flags=re.S); assert n,pat[:60]
rep('alt="Two Saffra bottles: For Her with a lavender chrome label, For Him with a blue chrome label, each with a silver cap and a holographic seal"','alt="Two Saffra jars: For Her in lavender chrome, For Him in blue chrome, each a slim square jar with a mirror cap and a holographic planet on the label"')
rep('alt="The Saffra For Her bottle with its lavender chrome label"','alt="The Saffra For Her jar in lavender chrome"')
rep('alt="The Saffra For Him bottle with its blue chrome label"','alt="The Saffra For Him jar in blue chrome"')
rep('alt="The Saffra for her bottle: a chrome label with a holographic planet, and a holographic seal over the silver cap"','alt="The Saffra for her jar: a slim square chrome jar with a holographic planet on the label"')
rep('A liquid chrome label with a holographic planet on the front, every dose printed on the back, and a seal on the cap that only your jar has. Spin it and check for yourself.','A slim square jar in liquid chrome, with a holographic planet on the front, every dose printed on the back, and a seal that only your jar has. Spin it and check for yourself.')
sub(r'<ul class="j3-list">.*?</ul>','''<ul class="j3-list">
          <li><em>01</em><div><b>Square, on purpose</b><span>Slim enough for a nightstand drawer, and it stands straight wherever you leave it.</span></div></li>
          <li><em>02</em><div><b>A planet on every jar</b><span>A holographic planet with an orbit line that runs all the way around the label, and another raised on the cap.</span></div></li>
          <li><em>03</em><div><b>Nothing hidden</b><span>All seven ingredients and their amounts, on the back panel, in plain type.</span></div></li>
          <li><em>04</em><div><b>A seal only your jar has</b><span>A holographic seal crosses the cap on the back, with its own code. <a href="#verify">Scan it to check your jar is real.</a></span></div></li>
        </ul>''')
sub(r'<div class="j3-shots">.*?</div>\n  </div>\n</section>','''<div class="j3-shots">
      <figure><img src="img/lid-top.webp" width="1600" height="1600" alt="The jar seen from above: a planet and its ring raised on the mirror cap" loading="lazy"><figcaption>A planet on the cap<small>Raised in the metal, so you can find it in the dark.</small></figcaption></figure>
      <figure><img src="img/seal-back.webp" width="1600" height="1600" alt="The back of the jar: a holographic seal with a QR code across the cap seam, above the Supplement Facts panel" loading="lazy"><figcaption>A code no other jar has<small>Scan the seal on the back to check yours.</small></figcaption></figure>
      <figure class="wide"><img src="img/set.jpg" width="2400" height="1800" alt="The for her and for him jars side by side" loading="lazy"><figcaption>Made as a pair<small>Lavender for her. Blue for him. One shelf.</small></figcaption></figure>
    </div>
  </div>
</section>''')
rep('A standard round supplement bottle in white, with a silver cap. The wow is the label: silver chrome film with a holographic foil planet, an orbit line that runs around the bottle, and a colour fade at the base, lavender for her and blue for him. Type is dark ink and kept clean. Every cap carries a holographic seal with its own QR code.','A slim square jar in liquid chrome with a flush mirror cap. The label is silver chrome film with a holographic foil planet, an orbit line that runs around the jar, and a colour fade at the base, lavender for her and blue for him. Type is dark ink and kept clean. A holographic seal with its own QR code crosses the cap seam on the back.')
s,n=re.subn(r'(src="img/duo\.webp"[^>]*?)width="\d+" height="\d+"',lambda m:m.group(1)+'width="%s" height="%s"'%tuple(sys.argv[2:4]),s); assert n
rep('alt="The Saffra For Her and For Him bottles side by side, each with a holographic seal on its cap"','alt="The Saffra For Her and For Him jars side by side, a ring of light around their caps"')
rep('alt="The For Her and For Him bottles with their caps lifted, showing the foil seals" style','alt="The For Her and For Him jars with their caps lifted, showing the foil seals" style')
# verify page
rep('Every Saffra bottle has a holographic seal on the cap with a code no other bottle has. Scan the seal with your phone camera, or type the code here.','Every Saffra jar has a holographic seal on the back with a code no other jar has. Scan the seal with your phone camera, or type the code here.')
rep('<figure><img src="img/lid-top.webp" width="1600" height="1600" alt="The holographic seal on the cap of a Saffra bottle, with its QR code and the code printed on the tail" loading="lazy"></figure>','<figure><img src="img/seal-back.webp" width="1600" height="1600" alt="The holographic seal on the back of a Saffra jar, with its QR code on the cap and the code printed below" loading="lazy"></figure>')
rep('It is the round holographic sticker on top of the cap. Its tail runs down onto the bottle and should be unbroken when your jar arrives.','It is the holographic strip on the back of the jar, across the seam between cap and jar. It should be unbroken when your jar arrives.')
rep('Three groups of letters and numbers, printed on the seal under the QR code.','Three groups of letters and numbers, printed on the seal under the QR code.')
open(P,'w').write(s); print('applied')
