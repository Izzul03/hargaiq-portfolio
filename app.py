import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from html import escape
import engine

st.set_page_config(page_title='HargaIQ · Market intelligence',page_icon='◐',layout='wide',initial_sidebar_state='collapsed')
INK='#252B26'; PAPER='#F8F5ED'; MUTED='#847C69'; ACCENT='#B94A2A'; TEAL='#28675A'; SAND='#E4DDCC'
st.markdown('''<style>
[data-testid="stHeader"]{height:0!important;background:transparent!important;pointer-events:none!important}
.block-container{max-width:1380px;padding:1.4rem 3rem 3rem}
[data-testid="stAppViewContainer"]{background:#F8F5ED}
html,body,[data-testid="stAppViewContainer"],.stMarkdown{font-family:Arial,Helvetica,sans-serif}
h1,h2,h3{font-family:Georgia,'Times New Roman',serif!important;font-weight:400!important;letter-spacing:-.035em!important;color:#252B26!important}
[data-testid="stMarkdownContainer"] p {line-height:1.55}
#MainMenu,footer,[data-testid="stToolbar"]{visibility:hidden}
.mast{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #B8B19E;padding:0 0 8px;gap:14px;flex-wrap:wrap}
.wordmark{font-family:Georgia,serif;font-size:32px;letter-spacing:-.07em;color:#252B26;font-weight:bold}.wordmark em{font-style:normal;color:#B94A2A}.tag{font-family:Arial,sans-serif;text-transform:uppercase;font-size:10px;letter-spacing:.16em;color:#7B6F59;line-height:1.5}
.mast-right{display:flex;align-items:center;gap:12px;font-size:12px;color:#5a5d51}.pulse{width:8px;height:8px;border-radius:50%;background:#28675A;display:inline-block}
.hero{padding:8px 0 6px;display:grid;grid-template-columns:1.4fr 1fr;gap:2em;align-items:end;border-bottom:1px solid #B8B19E}.hero h1{font-size:clamp(33px,3.6vw,52px);line-height:1.05;margin:4px 0}.hero p{font-size:14px;color:#5f6258;margin:0 0 6px;max-width:430px}.overline{font-size:10px;text-transform:uppercase;letter-spacing:.19em;color:#B94A2A;font-weight:bold}.note{font-size:12px;color:#6F6D62;line-height:1.5}
.kpi{border-top:2px solid #252B26;border-bottom:1px solid #B8B19E;padding:7px 0 5px;min-height:88px}.kpi label{display:block;text-transform:uppercase;letter-spacing:.13em;font-size:10px;color:#6f6d62;font-weight:bold}.kpi strong{font-family:Georgia,serif;font-weight:400;font-size:clamp(29px,2.7vw,43px);letter-spacing:-.055em;line-height:1.2;font-variant-numeric:tabular-nums;display:block;margin:3px 0}.kpi small{font-size:12px;color:#706b5c}.kpi.feature strong{color:#B94A2A}
.sectionhead{display:flex;justify-content:space-between;align-items:baseline;gap:12px;border-bottom:1px solid #B8B19E;padding:8px 0;margin-bottom:8px}.sectionhead h2{font-size:30px;margin:0}.sectionhead small{font-size:11px;color:#847C69;text-align:right}
.editorial{border-left:3px solid #B94A2A;background:#F0EBDD;padding:16px 20px;margin:13px 0}.editorial h3{font-size:23px;margin:0 0 4px}.editorial p{font-size:14px;margin:0;color:#56564B}.stButton button,[data-testid="stDownloadButton"] button{border-radius:4px!important;border:1px solid #a99d84!important;min-height:42px!important}.stSelectbox div[data-baseweb="select"]>div,.stMultiSelect div[data-baseweb="select"]>div{border-radius:3px!important;border:1px solid #b8b19e!important;background:#FCFAF4!important;min-height:44px}[data-testid="stSegmentedControl"] button{min-height:44px!important;border-radius:2px!important}.stDataFrame{border:1px solid #d0c7b4}.datafoot{border-top:1px solid #b8b19e;padding-top:12px;display:flex;justify-content:space-between;gap:10px;font-size:10px;text-transform:uppercase;letter-spacing:.09em;color:#6e6a5f;flex-wrap:wrap}
@media(max-width:700px){.block-container{padding:1rem .9rem 2rem}.hero{grid-template-columns:1fr;gap:6px;padding:8px 0}.hero h1{font-size:36px}.wordmark{font-size:30px}.sectionhead h2{font-size:25px}.mast-right{font-size:11px}.kpi{min-height:87px}.kpi strong{font-size:36px}}
</style>''',unsafe_allow_html=True)
@st.cache_data(show_spinner=False)
def data_info():return engine.validate()
@st.cache_data(show_spinner=False)
def catalog():return engine.catalog()
@st.cache_data(show_spinner=False,max_entries=16)
def history(s,d,i):return engine.history(s,d,i)
@st.cache_data(show_spinner=False,max_entries=16)
def market(s,d,i,dt):return engine.market(s,d,i,dt)
@st.cache_data(show_spinner=False,max_entries=16)
def districts(s,i,dt):return engine.districts(s,i,dt)
@st.cache_data(show_spinner=False,max_entries=8)
def basket(s,d,codes):return engine.basket(s,d,codes)

def rm(v):return f'RM {float(v):,.2f}'
def kpi(label,value,caption,highlight=False):st.markdown(f'<div class="kpi {"feature" if highlight else ""}"><label>{escape(label)}</label><strong>{escape(value)}</strong><small>{escape(caption)}</small></div>',unsafe_allow_html=True)
def section(title,caption=''):st.markdown(f'<div class="sectionhead"><h2>{escape(title)}</h2><small>{escape(caption)}</small></div>',unsafe_allow_html=True)
def insight(title,content):st.markdown(f'<div class="editorial"><h3>{escape(title)}</h3><p>{escape(content)}</p></div>',unsafe_allow_html=True)
def chart_base(fig,height=345):
    fig.update_layout(height=height,margin=dict(l=8,r=10,t=12,b=10),font=dict(family='Arial',size=12,color=INK),paper_bgcolor=PAPER,plot_bgcolor=PAPER,hovermode='x unified',legend=dict(orientation='h',y=1.04,x=0),xaxis=dict(showgrid=False,zeroline=False),yaxis=dict(showgrid=True,gridcolor=SAND,zeroline=False,tickprefix='RM '),showlegend=True)
    return fig

try: info=data_info(); items,places=catalog()
except Exception as e: st.error('Official snapshot unavailable or failed integrity checks. No fabricated data displayed.'); st.stop()
labels={int(x.item_code):f'{x.item}  ·  {x.unit}' for x in items.itertuples()}; options=list(labels)
st.markdown(f'<div class="mast"><div><div class="wordmark">harga<em>iq.</em></div><div class="tag">Malaysia / Price intelligence</div></div><div class="mast-right"><span class="pulse"></span> Verified snapshot <b>{escape(info["end"])}</b><span>·</span> KPDN + DOSM</div></div>',unsafe_allow_html=True)
st.markdown('<div class="hero"><div><div class="overline">The market brief / 01</div><h1>Malaysia price monitor</h1></div><p>Compare retail prices, build a basket and evaluate short-term forecasts.</p></div>',unsafe_allow_html=True)
nav=st.segmented_control('View', ['Market brief','Basket lab','Forecast studio','Data room'],default='Market brief',selection_mode='single',label_visibility='collapsed',key='nav') or 'Market brief'
if nav!='Data room':
    left,mid,right=st.columns([1,1,1.65]); states=sorted(places.state.unique().tolist())
    with left: state=st.selectbox('State',states,index=states.index('Kelantan') if 'Kelantan' in states else 0,key='state')
    dlist=['All districts']+sorted(places.loc[places.state==state,'district'].unique().tolist()); default=dlist.index('Pasir Puteh') if 'Pasir Puteh' in dlist else 0
    with mid: district=st.selectbox('District',dlist,index=default,key=f'district_{state}')
    with right:
        if nav=='Basket lab': st.caption('Choose an exact pack size below. Comparisons never mix different item codes or units.')
        else: item=st.selectbox('Product / pack',options,index=options.index(1),format_func=lambda x:labels[x],key='item')

if nav=='Market brief':
    h=history(state,district,item)
    if h.empty: st.warning('No prices recorded for this combination. Try All districts or another item.');st.stop()
    latest=h.iloc[-1]; day=latest.date.date(); m=market(state,district,item,day); comp=districts(state,item,day)
    older=h[h.date < latest.date]; prev=older.iloc[-1] if not older.empty else None
    change=(float(latest.median_price)/float(prev.median_price)-1)*100 if prev is not None and prev.median_price else None
    cells=st.columns(4)
    with cells[0]: kpi('Observed median',rm(latest.median_price),f'{day:%d %b %Y} · same pack',True)
    with cells[1]: kpi('Lowest reported',rm(latest.minimum),'Not guaranteed in stock')
    with cells[2]: kpi('Premises observed',str(int(latest.premises)),'Unique stores on selected date')
    with cells[3]: kpi('Vs previous observation',f'{change:+.1f}%' if change is not None else '—',f'{prev.date:%d %b}' if prev is not None else 'No prior date')
    a,b=st.columns([1.7,1]);
    with a:
        section('Price over time', 'Daily observed store median + middle 50%')
        rng=st.segmented_control('Period',['30 days','90 days','Full range'],default='90 days',label_visibility='collapsed') or '90 days'; hh=h if rng=='Full range' else h[h.date>=latest.date-pd.Timedelta(days=int(rng.split()[0])-1)]
        f=go.Figure();f.add_trace(go.Scatter(x=hh.date,y=hh.q25,line=dict(width=0),showlegend=False,hoverinfo='skip'));f.add_trace(go.Scatter(x=hh.date,y=hh.q75,fill='tonexty',fillcolor='rgba(185,74,42,.12)',line=dict(width=0),name='25–75 percentile',hoverinfo='skip'));f.add_trace(go.Scatter(x=hh.date,y=hh.median_price,mode='lines+markers',line=dict(color=ACCENT,width=2.5),marker=dict(size=4),name='Median'));st.plotly_chart(chart_base(f,330),width="stretch",config={'displayModeBar':False})
    with b:
        section('Across districts',f'{day:%d %b} · Same date')
        if comp.empty:st.info('No match on this date')
        else:
            v=comp.sort_values('median_price',ascending=False);f=go.Figure(go.Bar(x=v.median_price,y=v.district,orientation='h',marker_color=[ACCENT if x==district else TEAL for x in v.district],text=[f'{x:.2f}' for x in v.median_price],textposition='outside',customdata=v.premises,hovertemplate='%{y}: RM %{x:.2f}<br>%{customdata} premises<extra></extra>'));f.update_layout(height=365,margin=dict(l=0,r=45,t=10,b=0),paper_bgcolor=PAPER,plot_bgcolor=PAPER,font=dict(family='Arial',size=11,color=INK),xaxis=dict(gridcolor=SAND,tickprefix='RM ',rangemode='tozero'),yaxis=dict(showgrid=False),showlegend=False);st.plotly_chart(f,width="stretch",config={'displayModeBar':False})
    insight('The signal in the spread.',f'On {day:%d %b}, observed prices for this exact item ranged from {rm(latest.minimum)} to {rm(latest.maximum)} across {int(latest.premises)} premises. The median is a sample statistic, not the official CPI or a checkout quote.')
    section('Observed premises',f'{day:%d %B %Y} · Sorted by price')
    table=m[['premise','district','premise_type','price','reports']].rename(columns={'premise':'Premise','district':'District','premise_type':'Type','price':'Price (RM)','reports':'Source rows'})
    st.dataframe(table,hide_index=True,width="stretch",column_config={'Price (RM)':st.column_config.NumberColumn(format='RM %.2f')},height=min(440,75+35*len(table)))
    st.download_button('Download this observed price table',table.to_csv(index=False).encode('utf-8'),'hargaiq-observed-prices.csv','text/csv')
    st.caption('A price was observed on a given date; there may be missing premises, promotions, or changes since then. No stock, delivery, transport cost or opening hours implied.')

elif nav=='Basket lab':
    section('Build your basket','One exact pack per item · single snapshot date')
    defaults=[i for i in [1,93,1564] if i in labels]; selected=st.multiselect('Basket items (maximum 12)',options,default=defaults,format_func=lambda i:labels[i],max_selections=12)
    if not selected:st.info('Choose at least one item to compare.');st.stop()
    day,full,split=basket(state,district,tuple(selected))
    if day is None:st.warning('No common observation date for every chosen item. Reduce the basket or expand the district.');st.stop()
    st.caption(f'Latest date with all selected items observed somewhere in area: {day:%d %B %Y}. Comparison excludes stores missing even one item.')
    a,b,c=st.columns(3)
    with a:kpi('Lowest split-store total',rm(split.price.sum()),f'{split.premise_code.nunique()} premises · travel excluded',True)
    with b:kpi('Lowest full basket',rm(full.iloc[0].total) if not full.empty else '—','Complete stores only')
    with c:kpi('Complete premises',str(len(full)),f'{len(selected)} exact items')
    if full.empty:insight('No complete-store quote.','We found all items across different premises, but no single store has a recorded price for every selected item on that date. The split-store estimate is a theoretical comparison, not a recommendation to travel.')
    else:
        best=full.iloc[0]; insight('The one-stop option.',f'{best.premise} has the lowest complete observed basket at {rm(best.total)}. The difference versus the split-store total is {rm(best.total-split.price.sum())}; transport, stock and promotions are not included.')
        section('Single-store basket ranking','Complete observations only');st.dataframe(full[['premise','district','total']].rename(columns={'premise':'Premise','district':'District','total':'Total (RM)'}),hide_index=True,width="stretch",column_config={'Total (RM)':st.column_config.NumberColumn(format='RM %.2f')})
    section('Item-level price picks','Lowest reported price for each exact item'); split=split.assign(Product=split.item_code.map(labels));st.dataframe(split[['Product','premise','district','price']].rename(columns={'premise':'Premise','district':'District','price':'Price (RM)'}),hide_index=True,width="stretch",column_config={'Price (RM)':st.column_config.NumberColumn(format='RM %.2f')})

elif nav=='Forecast studio':
    section('Seven-day forecast','From last observed date · not a price guarantee');h=history(state,district,item);result=engine.forecast(h)
    if result['status']!='ready':st.warning(result['reason']);st.stop()
    a,b,c=st.columns(3); winner=result['method']; names={'seasonal_7d':'7-day seasonal','median_28d':'28-day median'}
    with a:kpi('Selected method',names[winner],f'{result["test_days"]} comparable held-out days',True)
    with b:kpi('Seasonal MAE',rm(result['mae']['seasonal_7d']),'Four non-overlapping windows')
    with c:kpi('Rolling median MAE',rm(result['mae']['median_28d']),'Same held-out days')
    st.caption(f"Forecast origin: {result['last']:%d %b %Y}. Any dates before today are historical projections from that origin, not live quotes.")
    p=result['forecast'];f=go.Figure(); hh=h.tail(60);f.add_trace(go.Scatter(x=hh.date,y=hh.median_price.where(hh.premises>=3),mode='lines+markers',line=dict(color=INK,width=2),name='Observed median',connectgaps=False));f.add_trace(go.Scatter(x=p.date,y=p.lower,line=dict(width=0),hoverinfo='skip',showlegend=False));f.add_trace(go.Scatter(x=p.date,y=p.upper,line=dict(width=0),fill='tonexty',fillcolor='rgba(185,74,42,.16)',name='Empirical error band'));f.add_trace(go.Scatter(x=p.date,y=p.forecast,mode='lines+markers',line=dict(color=ACCENT,dash='dash',width=2),name='Forecast'));st.plotly_chart(chart_base(f,390),width="stretch",config={'displayModeBar':False})
    insight('Baseline first, complexity later.',f'The comparison used chronological seven-day validation windows, requiring three observed premises daily and at least 14 comparable days. The band uses the 90th percentile of held-out absolute errors (RM {result["spread"]:.2f}); it is descriptive, not a calibrated prediction interval.')
    st.dataframe(p,hide_index=True,width="stretch",column_config={'date':st.column_config.DateColumn(format='DD MMM YYYY'),'forecast':st.column_config.NumberColumn(format='RM %.2f'),'lower':st.column_config.NumberColumn(format='RM %.2f'),'upper':st.column_config.NumberColumn(format='RM %.2f')});st.caption('This is evaluated forecasting for a portfolio; no current/next-day published prices are inferred. More complex ML models are a separate future benchmark.')

else:
    section('The data behind every number','Audit & provenance'); a,b,c=st.columns(3)
    with a:kpi('Raw records',f'{info["raw_rows"]:,}','Six official Parquet files')
    with b:kpi('Eligible records',f'{info["eligible_rows"]:,}','Valid mapped prices through cutoff',True)
    with c:kpi('Observed locations',f'{info["premises"]:,}',f'{info["states"]} states/FT · {info["items"]} items')
    insight('A frozen, reproducible snapshot.',f'Snapshot cutoff: {info["end"]}; {info["after_cutoff"]:,} later observations excluded, {info["unmatched_lookup"]:,} unmatched lookup rows and {info["invalid_price"]:,} invalid-price rows recorded (exclusion counts can overlap). File hashes and lookup key uniqueness verified before queries.')
    st.markdown('**Sources:** [KPDN/DOSM PriceCatcher](https://data.gov.my/data-catalogue/pricecatcher) · [Item lookup](https://data.gov.my/data-catalogue/lookup_item) · [Premise lookup](https://data.gov.my/data-catalogue/lookup_premise) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)')
    st.markdown('**Methodology:** join item and premise lookup on integer IDs; exclude invalid prices and observations after the cutoff; aggregate duplicates to one store/day/item median; aggregate store medians equally. Source records may not represent a random sample of Malaysia. Lookup metadata is the downloaded snapshot, not historical as-of metadata.')
    df=pd.DataFrame(info['manifest']['files'])[['file','bytes','sha256','url']];st.dataframe(df,hide_index=True,width="stretch")
    st.download_button('Download provenance manifest',pd.DataFrame(info['manifest']['files']).to_csv(index=False).encode('utf-8'),'hargaiq-source-manifest.csv','text/csv')
    st.markdown('**Portfolio boundaries:** public statistical data; no account, no API key, no checkout integration. Prices are observed, not real-time offers. No CPI claims. Forecast is historical baseline comparison; advanced ML and natural-language analytics are not active in this release.')

st.markdown('<div class="datafoot"><span>HargaIQ · Independent portfolio / 2026</span><span>Official source: KPDN &amp; DOSM · CC BY 4.0 · No affiliation</span></div>',unsafe_allow_html=True)
