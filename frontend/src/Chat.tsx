import {useEffect,useState,useRef} from 'react'
import {ArrowUp,BookOpen,Headphones,Package,ShoppingBag,Sparkles,Wallet,ArrowUpRight} from 'lucide-react'
import {demo,useApi} from './auth'
import type {Reply} from './api'

const suggestions=[
  {icon:Package,label:'Track an order',text:demo?'Track QB-1001':'Track QB-'},
  {icon:ShoppingBag,label:'Find a product',text:'Find bananas'},
  {icon:Wallet,label:'Check a refund',text:demo?'Check refund QB-1001 F-102 damaged':'Check refund QB-'},
  {icon:BookOpen,label:'Explore help topics',text:'What is the pickup policy?'}
]
type Message={text:string;mine?:boolean;error?:boolean;sources?:Reply['citations']}
export function Chat({hidden}:{hidden:boolean}){
  const client=useApi()
  const [messages,setMessages]=useState<Message[]>([])
  const [draft,setDraft]=useState(''),[busy,setBusy]=useState(false)
  const end=useRef<HTMLDivElement>(null),box=useRef<HTMLTextAreaElement>(null)
  useEffect(()=>{if(!hidden)end.current?.scrollIntoView({block:'end'})},[messages,busy,hidden])
  async function send(){
    const text=draft.trim()
    if(!text||busy||draft.length>4000)return
    setDraft('');setBusy(true)
    setMessages(old=>[...old,{text,mine:true}])
    try{
      const {data}=await client.chat(text)
      setMessages(old=>[...old,{text:data.answer,sources:data.citations}])
    }catch(err){setMessages(old=>[...old,{text:(err as Error).message,error:true}])}
    finally{setBusy(false)}
  }
  return <section hidden={hidden} className="chat">
    <div className="thread">
      {!messages.length?<div className="welcome">
        <div className="spark"><Sparkles size={32}/></div>
        <h1>How can I help today?</h1>
        <p>Ask about a product, an order or a support request.</p>
        <div className="choices">{suggestions.map(({icon:Icon,label,text})=>
          <button key={label} onClick={()=>{setDraft(text);box.current?.focus()}}>
            <span><Icon/></span>{label}<ArrowUpRight/>
          </button>)}</div>
        <a href="#tickets/new"><Headphones/>Talk to a person</a>
      </div>:<div className="messages" role="log" aria-label="Conversation">
        {messages.map((m,i)=><article key={i} className={m.mine?'mine':'reply'}>
          {!m.mine&&<b><Sparkles/>QuickBasket</b>}
          <p dir="auto" className={m.error?'error':''}>{m.text}</p>
          {!!m.sources?.length&&<section className="sources"><strong>Help center sources</strong>
            {m.sources.map((source,j)=><details key={j}><summary>{source.title} · {source.heading}</summary>
              <p>{source.excerpt}</p></details>)}</section>}
        </article>)}
        {busy&&<p role="status">Checking your request…</p>}
        <div ref={end}/>
      </div>}
    </div>
    <div className="compose">
      <form onSubmit={e=>{e.preventDefault();void send()}}>
        <textarea aria-label="Message" ref={box} rows={2} maxLength={4000} value={draft}
          onChange={e=>setDraft(e.target.value)} placeholder="Ask QuickBasket anything…"
          onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();void send()}}}/>
        {draft.length>3500&&<small>{draft.length}/4000</small>}
        <button className="primary" aria-label="Send message" disabled={busy||!draft.trim()}><ArrowUp/></button>
      </form>
      <small>Each message stands alone. Include the details needed for your request.</small>
    </div>
  </section>
}
