# Bundles emulator and ROM into a single page. usage: build_page.py <game folder> <rom> <page>
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import base64,html,json,sys
game,rom,page=sys.argv[1:];info=json.load(open(game+'/page.json',encoding='utf-8'))
js=open('web/vendor/jsnes.min.js').read().replace('</script','<\\/script')
t=open('web/template.html',encoding='utf-8').read()
notice='\n'.join(info['notice']+['Source code: '+info['source'],'Emulator: jsnes 3.1.0, unmodified. Copyright Ben Firshman, Apache License 2.0, https://github.com/bfirsh/jsnes'])
footer='%s %s. %s <a href="%s">Source code and licences</a>'%tuple(html.escape(info[k]) for k in('title','version','footer','source'))
licenses='\n\n'.join(open(f,encoding='utf-8').read() for f in('LICENSE','web/vendor/jsnes-LICENSE'))
assert '--' not in notice and '-->' not in licenses
for k,v in(('TITLE',html.escape(info['title'])),('HELP',html.escape(info['help'])),('NOTICE',notice),('FOOTER',footer),('LICENSES',licenses),('JSNES',js),('ROM',base64.b64encode(open(rom,'rb').read()).decode())): t=t.replace('/*%s*/'%k,v)
open(page,'w',encoding='utf-8').write(t)
