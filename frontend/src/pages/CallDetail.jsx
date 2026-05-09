import React, {useEffect, useState} from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';

export default function CallDetail(){
  const { sid } = useParams();
  const [call, setCall] = useState(null);
  useEffect(()=>{ axios.get(`/api/dashboard/calls/${sid}`).then(r => setCall(r.data)) }, [sid]);
  if(!call) return <div>Loading</div>;
  return (
    <div>
      <h2>Call {call.call_sid}</h2>
      <p>Caller: {call.caller}</p>
      <p>Status: {call.status}</p>
      <h3>Transcript</h3>
      <pre>{call.transcript}</pre>
    </div>
  );
}
