import React, { useEffect, useState } from 'react';
import axios from 'axios';

export default function Dashboard(){
  const [calls, setCalls] = useState([]);
  useEffect(()=>{
    fetchCalls();
    const ws = new WebSocket('wss://yourdomain.com/ws/updates');
    ws.onmessage = (evt) => {
      const d = JSON.parse(evt.data);
      if(d.type === 'call.update') fetchCalls();
    }
    return ()=> ws.close();
  }, []);

  async function fetchCalls(){
    const resp = await axios.get('/api/dashboard/calls');
    setCalls(resp.data);
  }

  return (
    <div>
      <h1>RLAI Dashboard</h1>
      <table>
        <thead><tr><th>Call SID</th><th>Caller</th><th>Status</th><th>Start</th></tr></thead>
        <tbody>
          {calls.map(c => (
            <tr key={c.call_sid}>
              <td><a href={`/call/${c.call_sid}`}>{c.call_sid}</a></td>
              <td>{c.caller}</td>
              <td>{c.status}</td>
              <td>{c.start_time}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
