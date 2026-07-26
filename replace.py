import sys

content = open('app.py').read()
content = content.replace('.st-key-nm_rec', '.st-key-nm_rec_wrapper')
open('app.py', 'w').write(content)
