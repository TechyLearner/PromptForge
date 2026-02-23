/**
 * PromptDetail page — view prompt, render with variables, version history.
 */

import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { promptsApi } from '../services/api';

export default function PromptDetail({ onToast }) {
    const { id } = useParams();
    const navigate = useNavigate();
    const [prompt, setPrompt] = useState(null);
    const [loading, setLoading] = useState(true);

    // Render form state
    const [variableValues, setVariableValues] = useState({});
    const [rendered, setRendered] = useState(null);
    const [rendering, setRendering] = useState(false);

    useEffect(() => {
        loadPrompt();
    }, [id]);

    async function loadPrompt() {
        try {
            const data = await promptsApi.get(id);
            setPrompt(data);
            // Initialize variable values
            const vals = {};
            (data.variables || []).forEach((v) => { vals[v] = ''; });
            setVariableValues(vals);
        } catch (err) {
            onToast(err.message, 'error');
            navigate('/prompts');
        } finally {
            setLoading(false);
        }
    }

    async function handleRender() {
        setRendering(true);
        try {
            const data = await promptsApi.render(id, variableValues);
            setRendered(data.rendered);
            onToast('Template rendered successfully', 'success');
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setRendering(false);
        }
    }

    async function handleDelete() {
        if (!confirm('Delete this prompt? This cannot be undone.')) return;
        try {
            await promptsApi.delete(id);
            onToast('Prompt deleted', 'success');
            navigate('/prompts');
        } catch (err) {
            onToast(err.message, 'error');
        }
    }

    function highlightVariables(template) {
        if (!template) return '';
        return template.replace(
            /\{\{\s*([a-zA-Z_]\w*)\s*\}\}/g,
            '<span class="highlight">{{$1}}</span>'
        );
    }

    function formatDate(dateStr) {
        if (!dateStr) return '';
        return new Date(dateStr).toLocaleDateString('en-US', {
            year: 'numeric', month: 'short', day: 'numeric',
            hour: '2-digit', minute: '2-digit',
        });
    }

    if (loading) {
        return <div className="loading-spinner"><div className="spinner" /></div>;
    }

    if (!prompt) return null;

    return (
        <div>
            {/* Header */}
            <div className="page-header">
                <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-md)', marginBottom: 'var(--space-xs)' }}>
                        <Link to="/prompts" className="btn btn-ghost btn-sm">← Back</Link>
                    </div>
                    <h2>{prompt.title}</h2>
                    <p className="subtitle">{prompt.description || 'No description'}</p>
                </div>
                <div style={{ display: 'flex', gap: 'var(--space-sm)' }}>
                    <Link to={`/prompts/${id}/edit`} className="btn btn-secondary">Edit</Link>
                    <button className="btn btn-danger" onClick={handleDelete}>Delete</button>
                </div>
            </div>

            {/* Meta info */}
            <div style={{ display: 'flex', gap: 'var(--space-lg)', marginBottom: 'var(--space-xl)', flexWrap: 'wrap' }}>
                <span className="version-badge" style={{ fontSize: 'var(--font-size-sm)' }}>
                    Version {prompt.current_version}
                </span>
                {prompt.tags?.map((tag) => (
                    <span
                        key={tag.id}
                        className="tag-badge"
                        style={{ borderColor: tag.color + '40', color: tag.color, background: tag.color + '15' }}
                    >
                        {tag.name}
                    </span>
                ))}
                <span style={{ color: 'var(--text-muted)', fontSize: 'var(--font-size-sm)' }}>
                    Created {formatDate(prompt.created_at)}
                </span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--space-xl)' }}>
                {/* Left: Template & Variables */}
                <div>
                    <h3 style={{ marginBottom: 'var(--space-md)', fontWeight: 600 }}>Template</h3>
                    <div
                        className="template-preview"
                        dangerouslySetInnerHTML={{ __html: highlightVariables(prompt.template) }}
                    />

                    {/* Variables */}
                    {prompt.variables?.length > 0 && (
                        <div style={{ marginTop: 'var(--space-xl)' }}>
                            <h3 style={{ marginBottom: 'var(--space-md)', fontWeight: 600 }}>
                                Variables ({prompt.variables.length})
                            </h3>
                            <div className="variables-list" style={{ marginBottom: 'var(--space-md)' }}>
                                {prompt.variables.map((v) => (
                                    <span key={v} className="variable-chip">{`{{${v}}}`}</span>
                                ))}
                            </div>

                            {/* Render Form */}
                            <div className="card" style={{ marginTop: 'var(--space-md)' }}>
                                <h4 style={{ marginBottom: 'var(--space-md)', fontWeight: 600, fontSize: 'var(--font-size-sm)' }}>
                                    🧪 Test Render
                                </h4>
                                {prompt.variables.map((v) => (
                                    <div key={v} className="form-group" style={{ marginBottom: 'var(--space-sm)' }}>
                                        <label className="form-label">{v}</label>
                                        <input
                                            type="text"
                                            className="form-input"
                                            placeholder={`Enter ${v}...`}
                                            value={variableValues[v] || ''}
                                            onChange={(e) => setVariableValues({ ...variableValues, [v]: e.target.value })}
                                        />
                                    </div>
                                ))}
                                <button
                                    className="btn btn-primary"
                                    onClick={handleRender}
                                    disabled={rendering}
                                    style={{ marginTop: 'var(--space-sm)' }}
                                >
                                    {rendering ? 'Rendering...' : '▶ Render Preview'}
                                </button>

                                {rendered !== null && (
                                    <div style={{ marginTop: 'var(--space-md)' }}>
                                        <label className="form-label">Rendered Output</label>
                                        <div className="rendered-output">{rendered}</div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}
                </div>

                {/* Right: Version History */}
                <div>
                    <h3 style={{ marginBottom: 'var(--space-md)', fontWeight: 600 }}>
                        Version History ({prompt.versions?.length || 0})
                    </h3>
                    {prompt.versions?.length > 0 ? (
                        <div className="version-timeline">
                            {prompt.versions.map((version) => (
                                <div key={version.id} className="version-item">
                                    <div className="version-header">
                                        <span className="version-number">v{version.version_number}</span>
                                        <span className="version-date">{formatDate(version.created_at)}</span>
                                    </div>
                                    {version.change_note && (
                                        <p className="version-note">{version.change_note}</p>
                                    )}
                                    <div className="version-template">{version.template}</div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p style={{ color: 'var(--text-muted)' }}>No version history available.</p>
                    )}
                </div>
            </div>
        </div>
    );
}
