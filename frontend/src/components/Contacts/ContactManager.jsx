// frontend/src/components/Contacts/ContactManager.jsx
import React, { useState, useEffect } from 'react';
import './ContactManager.css';

function ContactManager({ customerId, customerName }) {
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingContact, setEditingContact] = useState(null);
  const [formData, setFormData] = useState({
    contact_name: '',
    email: '',
    phone: '',
    position: '',
    is_primary: false
  });

  const API_URL = process.env.REACT_APP_API_URL || '/api/v1';

  useEffect(() => {
    if (customerId) {
      fetchContacts();
    }
  }, [customerId]);

  const fetchContacts = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_URL}/contacts/customer/${customerId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      
      const data = await response.json();
      const contactsArray = Array.isArray(data) ? data : (data.items || []);
      setContacts(contactsArray);
    } catch (error) {
      console.error('Error fetching contacts:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.contact_name || !formData.email) {
      alert('Please fill in required fields (Name and Email)');
      return;
    }
    
    try {
      let response;
      if (editingContact) {
        response = await fetch(`${API_URL}/contacts/${editingContact.contact_id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      } else {
        response = await fetch(`${API_URL}/contacts/customer/${customerId}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      }
      
      if (response.ok) {
        alert(editingContact ? 'Contact updated!' : 'Contact added!');
        setShowForm(false);
        setEditingContact(null);
        resetForm();
        fetchContacts();
      } else {
        const errorData = await response.json();
        alert(errorData.detail || 'Failed to save contact');
      }
    } catch (err) {
      console.error('Error saving contact:', err);
      alert('Error saving contact: ' + err.message);
    }
  };

  const handleEdit = (contact) => {
    setEditingContact(contact);
    setFormData({
      contact_name: contact.contact_name || '',
      email: contact.email || '',
      phone: contact.phone || '',
      position: contact.position || '',
      is_primary: contact.is_primary || false
    });
    setShowForm(true);
  };

  const handleDelete = async (contactId) => {
    if (window.confirm('Are you sure you want to delete this contact?')) {
      try {
        const response = await fetch(`${API_URL}/contacts/${contactId}`, {
          method: 'DELETE'
        });
        
        if (response.ok) {
          alert('Contact deleted successfully');
          fetchContacts();
        } else {
          alert('Failed to delete contact');
        }
      } catch (err) {
        alert('Error deleting contact: ' + err.message);
      }
    }
  };

  const handleSetPrimary = async (contactId) => {
    try {
      const response = await fetch(`${API_URL}/contacts/${contactId}/set-primary`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' }
      });
      
      if (response.ok) {
        alert('Primary contact updated');
        fetchContacts();
      } else {
        alert('Failed to set primary contact');
      }
    } catch (err) {
      alert('Error setting primary contact: ' + err.message);
    }
  };

  const resetForm = () => {
    setFormData({
      contact_name: '',
      email: '',
      phone: '',
      position: '',
      is_primary: false
    });
  };

  if (loading) {
    return (
      <div className="contacts-loading">
        <div className="spinner"></div>
        <p>Loading contacts...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="contacts-error">
        <p>Error: {error}</p>
        <button onClick={fetchContacts}>Retry</button>
      </div>
    );
  }

  return (
    <div className="contact-manager">
      <div className="contacts-header">
        <div>
          <h3>Contacts for {customerName}</h3>
          <p>Manage customer contacts and points of contact</p>
        </div>
        <button className="btn-add-contact" onClick={() => setShowForm(true)}>
          + Add Contact
        </button>
      </div>

      {showForm && (
        <div className="contact-form-modal">
          <div className="contact-form-content">
            <div className="form-header">
              <h3>{editingContact ? 'Edit Contact' : 'Add New Contact'}</h3>
              <button className="close-btn" onClick={() => { setShowForm(false); setEditingContact(null); resetForm(); }}>×</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Name *</label>
                <input
                  type="text"
                  value={formData.contact_name}
                  onChange={(e) => setFormData({...formData, contact_name: e.target.value})}
                  required
                  placeholder="Full name"
                />
              </div>

              <div className="form-group">
                <label>Email *</label>
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => setFormData({...formData, email: e.target.value})}
                  required
                  placeholder="email@example.com"
                />
              </div>

              <div className="form-group">
                <label>Phone</label>
                <input
                  type="tel"
                  value={formData.phone}
                  onChange={(e) => setFormData({...formData, phone: e.target.value})}
                  placeholder="+1 (555) 000-0000"
                />
              </div>

              <div className="form-group">
                <label>Position</label>
                <input
                  type="text"
                  value={formData.position}
                  onChange={(e) => setFormData({...formData, position: e.target.value})}
                  placeholder="e.g., CEO, Sales Manager"
                />
              </div>

              <div className="form-group checkbox">
                <label>
                  <input
                    type="checkbox"
                    checked={formData.is_primary}
                    onChange={(e) => setFormData({...formData, is_primary: e.target.checked})}
                  />
                  Set as primary contact
                </label>
              </div>

              <div className="form-actions">
                <button type="submit" className="btn-save">Save</button>
                <button type="button" className="btn-cancel" onClick={() => { setShowForm(false); setEditingContact(null); resetForm(); }}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {contacts.length === 0 ? (
        <div className="no-contacts">
          <p>No contacts found for this customer.</p>
          <button className="btn-add-first" onClick={() => setShowForm(true)}>
            Add First Contact
          </button>
        </div>
      ) : (
        <div className="contacts-list">
          {contacts.map(contact => (
            <div key={contact.contact_id || contact.id} className={`contact-card ${contact.is_primary ? 'primary' : ''}`}>
              {contact.is_primary && <div className="primary-badge">Primary</div>}
              <div className="contact-info">
                <h4>{contact.contact_name}</h4>
                <p className="position">{contact.position}</p>
                <p className="email">✉️ {contact.email}</p>
                {contact.phone && <p className="phone">📞 {contact.phone}</p>}
              </div>
              <div className="contact-actions">
                {!contact.is_primary && (
                  <button className="btn-primary-contact" onClick={() => handleSetPrimary(contact.contact_id)}>
                    Set as Primary
                  </button>
                )}
                <button className="btn-edit-contact" onClick={() => handleEdit(contact)}>Edit</button>
                <button className="btn-delete-contact" onClick={() => handleDelete(contact.contact_id)}>Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ContactManager;
