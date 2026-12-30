import json,sys
rows=json.load(open('rows.json')); a,b=int(sys.argv[1]),int(sys.argv[2])
for r in rows[a:b]: print(r[3],r[4],r[1]); print(open(f'info/{r[3]}.json').read().strip()); print()
