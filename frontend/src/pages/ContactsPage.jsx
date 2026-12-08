import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, getLeads } from "../services/leadService";

export default function ContactsPage() {
  const [rows, setRows] = useState([]); const [query, setQuery] = useState(""); const [error, setError] = useState("");
  useEffect(() => { getLeads({limit:100}).then(async leads => { const groups = await Promise.all(leads.map(async lead => (await api.get(`/leads/${lead.id}/contacts`)).data.map(contact => ({...contact, lead_name:lead.name, company_name:lead.company_name})))); setRows(groups.flat()); }).catch(() => setError("Unable to load contacts.")); }, []);
  const visible = rows.filter(c => `${c.name} ${c.email||""} ${c.lead_name}`.toLowerCase().includes(query.toLowerCase()));
  return <><div className="page-heading"><div><p className="eyebrow">PEOPLE DIRECTORY</p><h1>Contacts</h1><p className="muted">People associated with your leads.</p></div><Link className="button primary" to="/leads">Manage lead contacts</Link></div>{error&&<div className="error-box">{error}</div>}<section className="panel"><div className="toolbar"><input placeholder="Search contacts…" value={query} onChange={e=>setQuery(e.target.value)}/><span className="muted">{visible.length} contacts</span></div><div className="table-wrap"><table><thead><tr><th>CONTACT</th><th>ROLE</th><th>PHONE</th><th>LEAD</th></tr></thead><tbody>{visible.map(c=><tr key={c.id}><td><b>{c.name}</b><small>{c.email||"No email"}</small></td><td>{c.role||"—"}</td><td>{c.phone||"—"}</td><td><Link to={`/leads/${c.lead_id}`}>{c.lead_name}</Link><small>{c.company_name}</small></td></tr>)}</tbody></table>{!visible.length&&<div className="empty-state">No contacts found. Add contacts from a lead’s details page.</div>}</div></section></>;
}
