/**
 * Dashboard page — overview of prompt stats and recent activity.
 */

import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { promptsApi } from '../services/api';

export default function Dashboard({ onToast }) {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadStats();
    }, []);

    async function loadStats() {
        try {
            const data = await promptsApi.stats();
            setStats(data);
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setLoading(false);
        }
    }

    if (loading) {
        return (
            <div className="loading-spinner">
                <div className="spinner" />
            </div>
        );
    }

    if (!stats) {
        return (
            <div className="empty-state">
                <div className="empty-icon">⚠️</div>
                <h3>Failed to load dashboard</h3>
                <p>Please check that the backend server is running.</p>
            </div>
        );
    }

    return (
        <div>
            <div className="page-header">
                <div>
                    <h2>Dashboard</h2>
                    <p className="subtitle">Overview of your prompt library</p>
                </div>
                <Link to="/prompts/new" className="btn btn-primary">
                    + New Prompt
                </Link>
            </div>

            <div className="stats-grid">
                <div className="stat-card">
                    <div className="stat-value">{stats.total_prompts}</div>
                    <div className="stat-label">Total Prompts</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats.total_versions}</div>
                    <div className="stat-label">Total Versions</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats.total_collections}</div>
                    <div className="stat-label">Collections</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats.favorites}</div>
                    <div className="stat-label">Favorites</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats.total_tags}</div>
                    <div className="stat-label">Tags</div>
                </div>
            </div>

            <h3 style={{ marginBottom: 'var(--space-md)', fontWeight: 600 }}>Recent Prompts</h3>
            {stats.recent_prompts.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📝</div>
                    <h3>No prompts yet</h3>
                    <p>Create your first prompt to get started.</p>
                    <Link to="/prompts/new" className="btn btn-primary">
                        Create Prompt
                    </Link>
                </div>
            ) : (
                <div className="card-grid">
                    {stats.recent_prompts.map((prompt) => (
                        <Link to={`/prompts/${prompt.id}`} key={prompt.id} style={{ textDecoration: 'none', color: 'inherit' }}>
                            <div className="card">
                                <div className="card-header">
                                    <span className="card-title">{prompt.title}</span>
                                    <span className="version-badge">v{prompt.current_version}</span>
                                </div>
                                {prompt.description && (
                                    <p className="card-description">{prompt.description}</p>
                                )}
                                <div className="card-footer">
                                    <div className="variables-list">
                                        {(prompt.variables || []).slice(0, 3).map((v) => (
                                            <span key={v} className="variable-chip">{`{{${v}}}`}</span>
                                        ))}
                                        {(prompt.variables || []).length > 3 && (
                                            <span className="variable-chip">+{prompt.variables.length - 3}</span>
                                        )}
                                    </div>
                                    <div className="tag-list">
                                        {(prompt.tags || []).map((tag) => (
                                            <span
                                                key={tag.id}
                                                className="tag-badge"
                                                style={{ borderColor: tag.color + '40', color: tag.color, background: tag.color + '15' }}
                                            >
                                                {tag.name}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </Link>
                    ))}
                </div>
            )}
        </div>
    );
}
