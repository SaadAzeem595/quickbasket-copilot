export const categories = ['order_status','refund','delivery_problem','product_question','complaint','other'] as const
export type Details={summary:string;category:typeof categories[number];order_id:string|null}
export type Ticket=Details & {ticket_id:string;created_at:string|null;status:'OPEN'|'IN_PROGRESS'|'RESOLVED'|'CLOSED'}
export type Page={tickets:Ticket[];limit:number;offset:number}
export type Reply={answer:string;citations:{title:string;heading:string;excerpt:string}[]}
export type Session={access_token:string;expires_in:number;token_type:'bearer'}
const errors:Record<number,string>={
  401:'Invalid customer ID or password.',404:'Ticket or order not found.',
  422:'Check your details and try again.',429:'Too many requests. Please wait a minute.',
  503:'Service temporarily unavailable. Please try again later.'
}
export function api(token='',expire=()=>{}) {
  async function request<T>(path:string,body?:unknown) {
    const response=await fetch('/api/'+path,{
      method:body?'POST':'GET',cache:'no-store',redirect:'error',
      headers:{...(token?{Authorization:'Bearer '+token}:{}),...(body?{'Content-Type':'application/json'}:{})},
      body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(40000)
    }).catch(()=>{throw Error('Connection interrupted. Check your request before trying again.')})
    if(response.status===401 && token)expire()
    if(!response.ok)throw Error(errors[response.status] || 'Something went wrong. Please try again later.')
    const data:T=response.status===204?undefined:await response.json().catch(()=>{throw Error('Unexpected server response.')})
    return {data,status:response.status}
  }
  return {
    login:(customer_id:string,password:string)=>request<Session>('login',{customer_id,password}),
    logout:()=>request<void>('logout',{}),
    chat:(message:string)=>request<Reply>('chat',{message}),
    list:(offset:number)=>request<Page>('tickets?limit=20&offset='+offset),
    ticket:(id:string)=>request<Ticket>('tickets/'+encodeURIComponent(id)),
    create:(details:Details)=>request<Ticket>('tickets',details)
  }
}
