/**
 * PromptsList page — browse, search, and filter prompts.
 */

import { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { promptsApi, tagsApi } from '../services/api';

export default function PromptsList({ onToast }) {
    const [prompts, setPrompts] = useState([]);
    const [tags, setTags] = useState([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [selectedTag, setSelectedTag] = useState(null);

    useEffect(() => {
        loadData();
    }, []);

    async function loadData() {
        try {
            const [promptsData, tagsData] = await Promise.all([
                promptsApi.list(),
                tagsApi.list(),
            ]);
            setPrompts(promptsData);
            setTags(tagsData);
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setLoading(false);
        }
    }

    // Debounced search
    useEffect(() => {
        const timer = setTimeout(async () => {
            try {
                const params = {};
                if (search) params.search = search;
                if (selectedTag) params.tag_id = selectedTag;
                const data = await promptsApi.list(params);
                setPrompts(data);
            } catch (err) {
                // ignore search errors
            }
        }, 300);
        return () => clearTimeout(timer);
    }, [search, selectedTag]);

    async function handleDelete(e, id) {
        e.preventDefault();
        e.stopPropagation();
        if (!confirm('Delete this prompt? This cannot be undone.')) return;

        try {
            await promptsApi.delete(id);
            setPrompts((prev) => prev.filter((p) => p.id !== id));
            onToast('Prompt deleted', 'success');
        } catch (err) {
            onToast(err.message, 'error');
        }
    }

    async function toggleFavorite(e, prompt) {
        e.preventDefault();
        e.stopPropagation();
        try {
            await promptsApi.update(prompt.id, { is_favorite: !prompt.is_favorite });
            setPrompts((prev) =>
                prev.map((p) => (p.id === prompt.id ? { ...p, is_favorite: !p.is_favorite } : p))
            );
        } catch (err) {
            onToast(err.message, 'error');
        }
    }

    if (loading) {
        return <div className="loading-spinner"><div className="spinner" /></div>;
    }

    return (
        <div>
            <div className="page-header">
                <div>
                    <h2>Prompts</h2>
                    <p className="subtitle">{prompts.length} prompt{prompts.length !== 1 ? 's' : ''} in your library</p>
                </div>
                <Link to="/prompts/new" className="btn btn-primary">
                    + New Prompt
                </Link>
            </div>

            {/* Filters */}
            <div style={{ display: 'flex', gap: 'var(--space-md)', marginBottom: 'var(--space-xl)', flexWrap: 'wrap' }}>
                <div className="search-bar" style={{ flex: '1', minWidth: '200px' }}>
                    <span className="search-icon">🔍</span>
                    <input
                        type="text"
                        className="form-input"
                        placeholder="Search prompts..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        style={{ paddingLeft: '2.5rem' }}
                    />
                </div>
                <div className="tag-list" style={{ alignItems: 'center' }}>
                    <button
                        className={`tag-badge ${!selectedTag ? 'active' : ''}`}
                        onClick={() => setSelectedTag(null)}
                        style={{
                            cursor: 'pointer',
                            background: !selectedTag ? 'var(--accent-primary)' : 'var(--bg-input)',
                            color: !selectedTag ? 'white' : 'var(--text-secondary)',
                            borderColor: !selectedTag ? 'var(--accent-primary)' : 'var(--border-subtle)',
                        }}
                    >
                        All
                    </button>
                    {tags.map((tag) => (
                        <button
                            key={tag.id}
                            className="tag-badge"
                            onClick={() => setSelectedTag(selectedTag === tag.id ? null : tag.id)}
                            style={{
                                cursor: 'pointer',
                                borderColor: tag.color + '40',
                                color: selectedTag === tag.id ? 'white' : tag.color,
                                background: selectedTag === tag.id ? tag.color : tag.color + '15',
                            }}
                        >
                            {tag.name}
                        </button>
                    ))}
                </div>
            </div>

            {/* Prompt Cards */}
            {prompts.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📝</div>
                    <h3>{search || selectedTag ? 'No matching prompts' : 'No prompts yet'}</h3>
                    <p>{search || selectedTag ? 'Try adjusting your filters.' : 'Create your first prompt to get started.'}</p>
                    {!search && !selectedTag && (
                        <Link to="/prompts/new" className="btn btn-primary">
                            Create Prompt
                        </Link>
                    )}
                </div>
            ) : (
                <div className="card-grid">
                    {prompts.map((prompt) => (
                        <Link to={`/prompts/${prompt.id}`} key={prompt.id} style={{ textDecoration: 'none', color: 'inherit' }}>
                            <div className="card">
                                <div className="card-header">
                                    <span className="card-title">{prompt.title}</span>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-sm)' }}>
                                        <span className="version-badge">v{prompt.current_version}</span>
                                        <button
                                            className={`favorite-btn ${prompt.is_favorite ? 'active' : ''}`}
                                            onClick={(e) => toggleFavorite(e, prompt)}
                                            title={prompt.is_favorite ? 'Remove from favorites' : 'Add to favorites'}
                                        >
                                            {prompt.is_favorite ? '★' : '☆'}
                                        </button>
                                    </div>
                                </div>

                                {prompt.description && (
                                    <p className="card-description">
                                        {prompt.description.length > 120
                                            ? prompt.description.slice(0, 120) + '...'
                                            : prompt.description}
                                    </p>
                                )}

                                <div className="card-footer">
                                    <div className="variables-list">
                                        {(prompt.variables || []).slice(0, 4).map((v) => (
                                            <span key={v} className="variable-chip">{`{{${v}}}`}</span>
                                        ))}
                                        {(prompt.variables || []).length > 4 && (
                                            <span className="variable-chip">+{prompt.variables.length - 4}</span>
                                        )}
                                    </div>
                                    <button className="btn btn-danger btn-sm" onClick={(e) => handleDelete(e, prompt.id)}>
                                        Delete
                                    </button>
                                </div>

                                {prompt.tags?.length > 0 && (
                                    <div className="tag-list" style={{ marginTop: 'var(--space-sm)' }}>
                                        {prompt.tags.map((tag) => (
                                            <span
                                                key={tag.id}
                                                className="tag-badge"
                                                style={{ borderColor: tag.color + '40', color: tag.color, background: tag.color + '15' }}
                                            >
                                                {tag.name}
                                            </span>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </Link>
                    ))}
                </div>
            )}
        </div>
    );
}
