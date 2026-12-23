import {useEffect,useState} from 'react'
import {ArrowLeft,ChevronRight,Plus,RefreshCw,TicketCheck} from 'lucide-react'
import {categories,type Details,type Ticket,type Page} from './api'
import {useApi} from './auth'

const label=(s:string)=>s.toLowerCase().replaceAll('_',' ')
const date=(t:Ticket)=>t.created_at?new Date(t.created_at).toLocaleString():'Unavailable'
function Status({ticket}:{ticket:Ticket}){
  return <span className={'status '+ticket.status}>{label(ticket.status)}</span>
}
function Form({done}:{done:(t:Ticket,note:string)=>void}){
  const client=useApi()
  const [busy,setBusy]=useState(false),[error,setError]=useState('')
  return <form className="panel" onSubmit={async e=>{
    e.preventDefault()
    if(busy)return
    const data=new FormData(e.currentTarget)
    const summary=String(data.get('summary')).trim()
    if(!summary)return setError('Enter a brief summary.')
    setBusy(true);setError('')
    try{
      const result=await client.create({summary,category:data.get('category') as Details['category'],
        order_id:String(data.get('order')).trim()||null})
      done(result.data,result.status===201?'Ticket created.':'Existing active ticket found. No duplicate created.')
    }catch(err){setError((err as Error).message);setBusy(false)}
  }}>
    <h1>New ticket</h1><p>Submit a support request for human review.</p>
    <label>Summary<textarea required name="summary" maxLength={200} placeholder="Describe the issue in up to 200 characters" rows={4}/></label>
    <label>Category<select name="category" defaultValue="other">{categories.map(c=><option key={c} value={c}>{label(c)}</option>)}</select></label>
    <label>Order ID (optional)<input name="order" maxLength={12} placeholder="QB-1001"/></label>
    {error&&<p className="error" role="alert">{error}</p>}
    <button className="primary" disabled={busy}>{busy?'Creating…':'Create ticket'}</button>
  </form>
}
export function Tickets({route}:{route:string}){
  const client=useApi(),id=route.split('/')[1]
  const [page,setPage]=useState<Page>(),[offset,setOffset]=useState(0)
  const [detail,setDetail]=useState<Ticket>(),[notice,setNotice]=useState('')
  const [version,refresh]=useState(0),[error,setError]=useState(''),[busy,setBusy]=useState(false)
  useEffect(()=>{
    if(id==='new')return
    let active=true
    setBusy(true);setError('')
    async function load(){
      try{
        if(id){
          const result=await client.ticket(id)
          if(active)setDetail(result.data)
        }else{
          const result=await client.list(offset)
          if(active)setPage(result.data)
        }
      }catch(err){if(active)setError((err as Error).message)}
      finally{if(active)setBusy(false)}
    }
    void load()
    return ()=>{active=false}
  },[id,offset,client,version])
  return <section className="tickets"><div className="sheet">
    {id?<a href="#tickets"><ArrowLeft/>All tickets</a>:<div className="row">
      <h1>Support tickets</h1><button className="primary" onClick={()=>location.hash='tickets/new'}><Plus/>New ticket</button>
    </div>}
    {notice&&<p role="status" className="notice">{notice}</p>}
    {id!=='new'&&<button className="refresh" disabled={busy} onClick={()=>refresh(v=>v+1)}><RefreshCw/>Refresh</button>}
    {busy?<p role="status">Loading tickets…</p>:error?<p className="error" role="alert">{error}</p>:
      detail?<article className="panel"><div className="row"><b>{detail.ticket_id}</b><Status ticket={detail}/></div>
        <h2>{detail.summary}</h2>
        {id==='new'&&<a href={'#tickets/'+detail.ticket_id}>View saved ticket<ChevronRight/></a>}<dl>{[['Category',label(detail.category)],['Order ID',detail.order_id||'None'],['Created',date(detail)]].map(([name,value])=>
          <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}</dl></article>:
      id==='new'?<Form done={(ticket,note)=>{setDetail(ticket);setNotice(note)}}/>:
      page&&<>
        {page.tickets.length?<div className="ticket-list">{page.tickets.map(t=>
          <a key={t.ticket_id} href={'#tickets/'+t.ticket_id}><TicketCheck/>
            <div><strong>{t.summary}</strong><small>{t.ticket_id} · {date(t)}</small></div>
            <Status ticket={t}/><ChevronRight/></a>)}</div>:<p>{offset?'No more tickets.':'No support tickets yet.'}</p>}
        {(offset>0||page.tickets.length===page.limit)&&<div className="row pager">
          <button disabled={!offset} onClick={()=>setOffset(offset-page.limit)}>Previous</button>
          <span>Page {offset/page.limit+1}</span>
          <button disabled={page.tickets.length<page.limit} onClick={()=>setOffset(offset+page.limit)}>Next</button></div>}
      </>}
  </div></section>
}
