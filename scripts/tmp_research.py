# כלי מחקר זמני (ענף water-search בלבד): פרטי מוצרים לפי מספר + חיפושים
import os, json, time, hmac, hashlib, requests
APP_KEY='553904'; SECRET=os.environ['ALI_APP_SECRET'].strip(); URL='https://api-sg.aliexpress.com/sync'
def call(method, **params):
    for a in range(4):
        p={'app_key':APP_KEY,'method':method,'sign_method':'sha256','timestamp':str(int(time.time()*1000))}
        p.update({k:str(v) for k,v in params.items()})
        p['sign']=hmac.new(SECRET.encode(),''.join(k+p[k] for k in sorted(p)).encode(),hashlib.sha256).hexdigest().upper()
        try: r=requests.post(URL,data=p,timeout=30).json()
        except Exception as e: r={'error':str(e)}
        if 'ApiCallLimit' in str(r)[:300]: time.sleep(2+2*a); continue
        return r
    return r
def rec(x,q=None):
    return {'id':str(x.get('product_id')),'title':x.get('product_title',''),'shop':x.get('shop_name',''),'price':x.get('target_sale_price'),
            'rating':x.get('evaluate_rate'),'sold':x.get('lastest_volume'),'img':x.get('product_main_image_url'),'q':q}
out={'details':[], 'search':{} ,'errors':[]}
ids=[l.strip() for l in open('search/ids.txt') if l.strip() and not l.startswith('#')]
import re as _re
out['resolved']={}
for u in [l.strip() for l in open('search/links.txt') if l.strip()]:
    try:
        h=requests.get(u,allow_redirects=True,timeout=30,headers={'User-Agent':'Mozilla/5.0'})
        chain=[x.headers.get('location','') for x in h.history]+[h.url]
        m=_re.search(r'/item/(\d+)\.html',' '.join(chain)) or _re.search(r'productIds?=(\d+)',' '.join(chain))
        out['resolved'][u]={'chain':chain[:6],'id':m.group(1) if m else None}
        if m: ids.append(m.group(1))
    except Exception as e: out['resolved'][u]={'err':str(e)}
r=call('aliexpress.affiliate.productdetail.get',product_ids=','.join(ids),target_currency='USD',target_language='EN',country='IL',tracking_id='campsite')
root=r.get('aliexpress_affiliate_productdetail_get_response',{}).get('resp_result',{})
for x in ((root.get('result') or {}).get('products') or {}).get('product',[]): out['details'].append(rec(x))
if not out['details']: out['errors'].append(str(r)[:400])
for q in [l.strip() for l in open('search/research.txt') if l.strip() and not l.startswith('#')]:
    res=call('aliexpress.affiliate.product.query',keywords=q,ship_to_country='IL',target_currency='USD',target_language='EN',page_size=50,page_no=1,sort='LAST_VOLUME_DESC',tracking_id='campsite')
    root=(res.get('aliexpress_affiliate_product_query_response') or {}).get('resp_result') or {}
    out['search'][q]=[rec(x,q) for x in ((root.get('result') or {}).get('products') or {}).get('product',[])]
    time.sleep(0.4)
json.dump(out,open('search/research.json','w'),ensure_ascii=False,indent=1)
print(len(out['details']),'details')
