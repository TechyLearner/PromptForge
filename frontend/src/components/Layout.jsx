/**
 * Layout component — app shell with sidebar navigation.
 */

import { NavLink } from 'react-router-dom';

export default function Layout({ children }) {
    return (
        <div className="app-layout">
            <aside className="sidebar">
                <div className="sidebar-logo">
                    <div className="logo-icon">⚡</div>
                    <h1>PromptForge</h1>
                </div>
                <nav className="sidebar-nav">
                    <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                        <span className="nav-icon">📊</span>
                        Dashboard
                    </NavLink>
                    <NavLink to="/prompts" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                        <span className="nav-icon">📝</span>
                        Prompts
                    </NavLink>
                    <NavLink to="/collections" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                        <span className="nav-icon">📁</span>
                        Collections
                    </NavLink>
                </nav>
                <div style={{ padding: 'var(--space-md)', borderTop: '1px solid var(--border-subtle)', fontSize: 'var(--font-size-xs)', color: 'var(--text-muted)' }}>
                    PromptForge v1.0
                </div>
            </aside>
            <main className="main-content">
                {children}
            </main>
        </div>
    );
}
