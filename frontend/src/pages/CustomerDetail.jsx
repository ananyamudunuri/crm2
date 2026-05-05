// frontend/src/pages/CustomerDetail.jsx
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import ContactManager from '../components/Contacts/ContactManager';
import './CustomerDetail.css';

function CustomerDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [customer, setCustomer] = useState(null);
  const [affiliations, setAffiliations] = useState([]);
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('details');
  const [showEditModal, setShowEditModal] = useState(false);
  const [formData, setFormData] = useState({
    customer_name: '',
    email: '',
    phone: '',
    location: '',
    industry: '',
    website: '',
    linkedin_url: '',
    no_of_employees: '',
    established_year: '',
    status: 'ACTIVE'
  });

  const API_URL = process.env.REACT_APP_API_URL || '/api/v1';

  useEffect(() => {
    if (id) {
      fetchCustomerDetails();
    }
  }, [id]);

  const fetchCustomerDetails = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const customerRes = await fetch(`${API_URL}/customers/${id}`);
      if (!customerRes.ok) throw new Error('Failed to fetch customer');
      const customerData = await customerRes.json();
      setCustomer(customerData);
      
      const affiliationsRes = await fetch(`${API_URL}/affiliations/?skip=0&limit=100`);
      const allAffiliationsData = await affiliationsRes.json();
      const allAffiliations = allAffiliationsData.items || [];
      const customerAffiliations = allAffiliations.filter(
        aff => aff.parent_customer_id === id || aff.affiliate_customer_id === id
      );
      setAffiliations(customerAffiliations);
      
      const notesRes = await fetch(`${API_URL}/notes/customer/${id}`);
      const notesData = await notesRes.json();
      const notesArray = notesData.items || [];
      setNotes(notesArray);
      
    } catch (err) {
      console.error('Error:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEditClick = () => {
    setFormData({
      customer_name: customer.customer_name || '',
      email: customer.email || '',
      phone: customer.phone || '',
      location: customer.location || '',
      industry: customer.industry || '',
      website: customer.website || '',
      linkedin_url: customer.linkedin_url || '',
      no_of_employees: customer.no_of_employees || '',
      established_year: customer.established_year || '',
      status: customer.status || 'ACTIVE'
    });
    setShowEditModal(true);
  };

  const handleUpdateCustomer = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch(`${API_URL}/customers/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      
      if (response.ok) {
        alert('Customer updated successfully');
        setShowEditModal(false);
        fetchCustomerDetails();
      } else {
        alert('Failed to update customer');
      }
    } catch (err) {
      alert('Error updating customer');
    }
  };

  const handleStatusChange = async (newStatus) => {
    try {
      const response = await fetch(`${API_URL}/customers/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus })
      });
      
      if (response.ok) {
        setCustomer({ ...customer, status: newStatus });
        alert(`Status updated to ${newStatus}`);
      } else {
        alert('Failed to update status');
      }
    } catch (err) {
      alert('Error updating status');
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '—';
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  if (loading) {
    return <div className="loading-container"><div className="spinner"></div><p>Loading...</p></div>;
  }

  if (error) {
    return <div className="error-container"><h2>Error</h2><p>{error}</p><button onClick={() => navigate('/customers')}>Back</button></div>;
  }

  if (!customer) {
    return <div className="error-container"><h2>Customer not found</h2><button onClick={() => navigate('/customers')}>Back</button></div>;
  }

  return (
    <div className="customer-detail-container">
      <div className="detail-header">
        <button className="back-btn" onClick={() => navigate('/customers')}>← Back</button>
        <div className="customer-title">
          <h1>{customer.customer_name}</h1>
          <select 
            value={customer.status} 
            onChange={(e) => handleStatusChange(e.target.value)}
            className="status-select-dropdown"
          >
            <option value="ACTIVE">🟢 Active</option>
            <option value="INACTIVE">🔴 Inactive</option>
            <option value="BLOCKED">🚫 Blocked</option>
          </select>
        </div>
        <button className="btn-edit" onClick={handleEditClick}>✏️ Edit</button>
      </div>

      <div className="tab-navigation">
        <button className={`tab-btn ${activeTab === 'details' ? 'active' : ''}`} onClick={() => setActiveTab('details')}>Details</button>
        <button className={`tab-btn ${activeTab === 'contacts' ? 'active' : ''}`} onClick={() => setActiveTab('contacts')}>Contacts</button>
        <button className={`tab-btn ${activeTab === 'affiliations' ? 'active' : ''}`} onClick={() => setActiveTab('affiliations')}>Affiliations</button>
        <button className={`tab-btn ${activeTab === 'notes' ? 'active' : ''}`} onClick={() => setActiveTab('notes')}>Notes</button>
      </div>

      <div className="tab-content">
        {activeTab === 'details' && (
          <div className="details-tab">
            <div className="info-grid">
              <div className="info-card">
                <h3>Basic Information</h3>
                <div className="info-row"><span className="info-label">Name:</span><span className="info-value">{customer.customer_name}</span></div>
                <div className="info-row"><span className="info-label">Industry:</span><span className="info-value">{customer.industry || '—'}</span></div>
                <div className="info-row"><span className="info-label">Since:</span><span className="info-value">{formatDate(customer.created_at)}</span></div>
              </div>
              <div className="info-card">
                <h3>Contact Information</h3>
                <div className="info-row"><span className="info-label">Email:</span><span className="info-value">{customer.email || '—'}</span></div>
                <div className="info-row"><span className="info-label">Phone:</span><span className="info-value">{customer.phone || '—'}</span></div>
                <div className="info-row"><span className="info-label">Location:</span><span className="info-value">{customer.location || '—'}</span></div>
              </div>
              <div className="info-card">
                <h3>Business Information</h3>
                <div className="info-row"><span className="info-label">Employees:</span><span className="info-value">{customer.no_of_employees || '—'}</span></div>
                <div className="info-row"><span className="info-label">Founded:</span><span className="info-value">{customer.established_year || '—'}</span></div>
              </div>
            </div>
          </div>
        )}
        {activeTab === 'contacts' && <ContactManager customerId={id} customerName={customer.customer_name} />}
        {activeTab === 'affiliations' && (
          <div><h3>Affiliations ({affiliations.length})</h3>
            {affiliations.map(aff => <div key={aff.affiliation_id}>{aff.parent_customer_name} ↔ {aff.affiliate_customer_name}</div>)}
          </div>
        )}
        {activeTab === 'notes' && (
          <div><h3>Notes ({notes.length})</h3>
            {notes.map(note => <div key={note.note_id}><strong>{note.note_type}</strong>: {note.note_text}</div>)}
          </div>
        )}
      </div>

      {/* Edit Modal */}
      {showEditModal && (
        <div className="modal-overlay" onClick={() => setShowEditModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>Edit Customer</h2>
            <form onSubmit={handleUpdateCustomer}>
              <div className="form-group"><label>Name</label><input value={formData.customer_name} onChange={(e) => setFormData({...formData, customer_name: e.target.value})} required /></div>
              <div className="form-group"><label>Email</label><input value={formData.email} onChange={(e) => setFormData({...formData, email: e.target.value})} /></div>
              <div className="form-group"><label>Phone</label><input value={formData.phone} onChange={(e) => setFormData({...formData, phone: e.target.value})} /></div>
              <div className="form-group"><label>Location</label><input value={formData.location} onChange={(e) => setFormData({...formData, location: e.target.value})} /></div>
              <div className="form-group"><label>Industry</label><input value={formData.industry} onChange={(e) => setFormData({...formData, industry: e.target.value})} /></div>
              <div className="form-group"><label>Employees</label><input type="number" value={formData.no_of_employees} onChange={(e) => setFormData({...formData, no_of_employees: e.target.value})} /></div>
              <div className="form-group"><label>Founded Year</label><input type="number" value={formData.established_year} onChange={(e) => setFormData({...formData, established_year: e.target.value})} /></div>
              <div className="form-group">
                <label>Status</label>
                <select value={formData.status} onChange={(e) => setFormData({...formData, status: e.target.value})}>
                  <option value="ACTIVE">🟢 Active</option>
                  <option value="INACTIVE">🔴 Inactive</option>
                  <option value="BLOCKED">🚫 Blocked</option>
                </select>
              </div>
              <button type="submit">Save</button>
              <button type="button" onClick={() => setShowEditModal(false)}>Cancel</button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default CustomerDetail;
