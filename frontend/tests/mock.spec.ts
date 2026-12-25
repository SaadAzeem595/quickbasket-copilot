import {test,expect} from '@playwright/test'
import {randomUUID} from 'node:crypto'
const ticket={ticket_id:'T-0001',summary:'Missing apples',status:'OPEN',category:'other',order_id:null,created_at:'2026-12-21T10:00:00Z'}
test.beforeEach(async ({page})=>{
  const session=randomUUID()
  await page.route('**/api/**',async route=>{
    const req=route.request(), url=new URL(req.url())
    if(url.pathname==='/api/login') return route.fulfill({json:{access_token:session,expires_in:3600,token_type:'bearer'}})
    expect(req.headers().authorization).toBe('Bearer '+session)
    if(url.pathname==='/api/chat'){
      const msg=req.postDataJSON().message
      if(msg==='expire')return route.fulfill({status:401})
      if(msg==='slow') {await new Promise(r=>setTimeout(r,600));return route.fulfill({status:503,body:'private error'})}
      return route.fulfill({json:msg==='refund'?{answer:'Request RR-test PENDING_APPROVAL. No refund has been issued.',citations:[]}:
        {answer:'<script>unsafe</script> [link](javascript:alert(1))',citations:[{title:'Guide',heading:'Apples',excerpt:'Sample excerpt'}]}})
    }
    if(req.method()==='POST')return route.fulfill({status:201,json:ticket})
    return route.fulfill({json:url.search?{tickets:[ticket],limit:20,offset:0}:ticket})
  })
  await page.goto('/#tickets')
  await expect(page.getByRole('heading',{name:'Welcome back'})).toBeVisible()
  await page.getByLabel('Customer ID').fill('demo-a')
  await page.getByLabel('Password',{exact:true}).fill(randomUUID())
  await page.getByRole('button',{name:'Sign in'}).click()
})
test('W session protected navigation, expiry and reload',async({page})=>{
  await page.getByRole('link',{name:'AI Assistant'}).click()
  await page.getByRole('textbox').fill('expire')
  await page.keyboard.press('Enter')
  await expect(page.getByText(/session expired/i)).toBeVisible()
  await page.reload()
  await expect(page.getByLabel('Customer ID')).toBeVisible()
})
test('W chat loading, errors, safe sources and pending text',async({page})=>{
  await page.getByRole('link',{name:'AI Assistant'}).click()
  for(const msg of ['slow','help','refund']){
    await page.getByRole('textbox').fill(msg)
    await page.keyboard.press('Enter')
    if(msg==='slow'){
      await expect(page.getByRole('button',{name:'Send message'})).toBeDisabled()
      await expect(page.getByText(/temporarily unavailable/i)).toBeVisible()
      await expect(page.getByText('private error')).toHaveCount(0)
    }
    if(msg==='help'){
      await page.getByText(/Guide/).click()
      await expect(page.getByText('Sample excerpt')).toBeVisible()
      await expect(page.getByText('<script>unsafe</script>')).toBeVisible()
      await expect(page.locator('.reply a, .reply script')).toHaveCount(0)
      await expect(page.getByText('[link](javascript:alert(1))')).toBeVisible()
    }
  }
  await expect(page.getByText(/PENDING_APPROVAL/)).toBeVisible()
  await page.getByRole('button',{name:'New chat'}).click()
  await expect(page.getByText(/PENDING_APPROVAL/)).toHaveCount(0)
})
test('W list, create and open ticket detail',async({page})=>{
  await page.getByRole('link',{name:'My Tickets'}).click()
  await page.getByText('Missing apples').click()
  await expect(page.getByText('Created',{exact:true})).toBeVisible()
  await page.getByRole('link',{name:'My Tickets'}).click()
  await page.getByRole('button',{name:'New ticket'}).click()
  await page.getByLabel('Summary').fill('Missing apples')
  await page.getByRole('button',{name:'Create ticket'}).click()
  await expect(page.getByText(/Ticket created/)).toBeVisible()
})

test('G18 interrupted write has no implicit retry or browser persistence',async({page})=>{
  let count=0
  await page.getByRole('link',{name:'My Tickets'}).click()
  await page.getByRole('button',{name:'New ticket'}).click()
  await page.route('**/api/tickets',async route=>{
    count++
    await route.abort('failed')
  })
  await page.getByLabel('Summary').fill('Sample')
  await page.getByRole('button',{name:'Create ticket'}).click()
  await expect(page.getByRole('alert')).toContainText('Connection interrupted')
  expect(count).toBe(1)
  expect(await page.evaluate(()=>[localStorage.length,sessionStorage.length])).toEqual([0,0])
})
