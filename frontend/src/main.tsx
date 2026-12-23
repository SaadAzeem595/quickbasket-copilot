import {useEffect,useMemo,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ShoppingBasket,MessagesSquare,TicketCheck,LogOut,SquarePen,Headphones,ArrowRight,LockKeyhole,Eye,EyeOff,UserRound} from 'lucide-react'
import {api,type Session} from './api'
import {Chat} from './Chat'
import {Tickets} from './Tickets'
import {Auth,demo} from './auth'
import './style.css'

export function Brand(){return <div className="brand"><span><ShoppingBasket size={25}/></span>QuickBasket{demo&&<small className="demo">Demo</small>}</div>}
function Login({onLogin,notice}:{onLogin:(s:Session,id:string)=>void;notice:string}){
  const [busy,setBusy]=useState(false),[error,setError]=useState(notice),[show,setShow]=useState(false)
  return <main className="login">
    <section className="hero">
      <Brand/>
      <div><div className="eyebrow">CUSTOMER SUPPORT</div><h1>Help for every<br/>basket<span>.</span></h1>
      <p>Track orders, get quick answers and manage support requests in one place.</p></div>
      <img src="/assets/basket.svg" alt=""/>
    </section>
    <section className="access"><form onSubmit={async e=>{
      e.preventDefault()
      if(busy)return
      const form=new FormData(e.currentTarget),id=String(form.get('customer')).trim()
      if(!id)return setError('Enter your customer ID.')
      setBusy(true);setError('')
      try{onLogin((await api().login(id,String(form.get('password')))).data,id)}
      catch(err){setError((err as Error).message);setBusy(false)}
    }}>
      <h2>Welcome back</h2><p>Sign in to your QuickBasket support account.</p>
      <label htmlFor="customer">Customer ID</label>
      <div className="field"><UserRound/><input id="customer" name="customer" placeholder="Enter your customer ID" autoComplete="username" required maxLength={64}/></div>
      <label htmlFor="password">Password</label>
      <div className="field"><LockKeyhole/><input id="password" name="password" type={show?'text':'password'} placeholder="Enter your password" autoComplete="current-password" required maxLength={256}/>
      <button type="button" aria-label={show?'Hide password':'Show password'} onClick={()=>setShow(!show)}>{show?<EyeOff/>:<Eye/>}</button></div>
      {error&&<p className="error" role="alert">{error}</p>}
      <button className="primary" disabled={busy}>{busy?'Signing in…':'Sign in'}<ArrowRight/></button>
    </form></section>
  </main>
}
function App(){
  const [user,setUser]=useState<{session:Session;id:string}|null>(null)
  const [notice,setNotice]=useState(''),[route,setRoute]=useState(location.hash)
  const [turn,setTurn]=useState(0)
  function exit(message:string){setUser(null);setNotice(message);location.hash=''}
  const client=useMemo(()=>api(user?.session.access_token,()=>{
    setUser(current=>current===user?null:current);setNotice('Session expired. Please sign in again.')
  }),[user])
  useEffect(()=>{
    const change=()=>setRoute(location.hash)
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  useEffect(()=>{
    if(!user)return
    const timer=setTimeout(()=>exit('Session expired. Please sign in again.'),user.session.expires_in*1000)
    return ()=>clearTimeout(timer)
  },[user])
  if(!user)return <Login notice={notice} onLogin={(session,id)=>setUser({session,id})}/>
  const tickets=route.startsWith('#tickets')
  return <Auth.Provider value={client}><div className="shell">
    <aside><Brand/>
      <button className="primary new" onClick={()=>{setTurn(t=>t+1);location.hash='assistant'}}><SquarePen/>New chat</button>
      <nav>
        <a href="#assistant" aria-current={!tickets?'page':undefined}><MessagesSquare/>AI Assistant</a>
        <a href="#tickets" aria-current={tickets?'page':undefined}><TicketCheck/>My Tickets</a>
      </nav>
      <a className="human" href="#tickets/new"><Headphones/>Talk to a person</a>
      <div className="account"><b>{user.id[0].toUpperCase()}</b><div>{user.id}<small>Customer</small></div>
      <button aria-label="Log out" title="Log out" onClick={()=>{
        exit('');client.logout().catch(()=>setNotice('Signed out locally. Server logout could not be confirmed.'))
      }}><LogOut/></button></div>
    </aside>
    <main className="workspace">
      <header><strong>{tickets?'My Tickets':'AI Assistant'}</strong><span><LockKeyhole/>Private session</span></header>
      <Chat key={turn} hidden={tickets}/>
      {tickets&&<Tickets key={route} route={route}/>}
    </main>
  </div></Auth.Provider>
}
createRoot(document.getElementById('root')!).render(<App/>)
