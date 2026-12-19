import axios from 'axios'
export const api=axios.create({baseURL:'/api'})
api.interceptors.request.use(config=>{
 const token=sessionStorage.token
 if(token)config.headers.Authorization='Bearer '+token
 return config
})
api.interceptors.response.use(r=>r,e=>{
 if(e.response?.status===401&&sessionStorage.token){
  sessionStorage.removeItem('token')
  location.reload()
 }
 return Promise.reject(e)
})
export function message(e){
 const d=e.response?.data?.detail
 return typeof d==='string'?d:d?.[0]?.msg||e.message||'Request failed'
}
export function download(blob,name){
 const url=URL.createObjectURL(blob)
 const a=document.createElement('a')
 a.href=url
 a.download=name
 a.click()
 setTimeout(()=>URL.revokeObjectURL(url),30000)
}
export function csv(rows,name){
 const keys=Object.keys(rows[0])
 const escape=v=>'"'+String(v??'').replace(/^[\s]*[=+@-]/,s=>"'"+s).replaceAll('"','""')+'"'
 const lines=[keys,...rows.map(r=>keys.map(k=>r[k]))]
 download(new Blob(['\ufeff',lines.map(l=>l.map(escape).join(',')).join('\r\n')],{type:'text/csv'}),name+'.csv')
}
