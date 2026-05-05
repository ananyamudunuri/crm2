import React from 'react';
import './Header.css';

function Header() {
  return (
    <header className="app-header">
      <div className="header-content">
        <h1 className="app-title">Meridian BRM Platform</h1>
        <div className="header-right">
          <span className="system-status">System Online</span>
        </div>
      </div>
    </header>
  );
}

export default Header;
