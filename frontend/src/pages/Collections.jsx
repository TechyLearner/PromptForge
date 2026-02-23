/**
 * Collections page — manage prompt collections.
 */

import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { collectionsApi } from '../services/api';

export default function Collections({ onToast }) {
    const [collections, setCollections] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editingId, setEditingId] = useState(null);
    const [form, setForm] = useState({ name: '', description: '' });
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        loadCollections();
    }, []);

    async function loadCollections() {
        try {
            const data = await collectionsApi.list();
            setCollections(data);
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setLoading(false);
        }
    }

    function openCreate() {
        setForm({ name: '', description: '' });
        setEditingId(null);
        setShowModal(true);
    }

    function openEdit(col) {
        setForm({ name: col.name, description: col.description || '' });
        setEditingId(col.id);
        setShowModal(true);
    }

    async function handleSubmit(e) {
        e.preventDefault();
        if (!form.name.trim()) {
            onToast('Name is required', 'error');
            return;
        }

        setSaving(true);
        try {
            if (editingId) {
                await collectionsApi.update(editingId, form);
                onToast('Collection updated', 'success');
            } else {
                await collectionsApi.create(form);
                onToast('Collection created', 'success');
            }
            setShowModal(false);
            loadCollections();
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setSaving(false);
        }
    }

    async function handleDelete(id) {
        if (!confirm('Delete this collection? Prompts will be unlinked but not deleted.')) return;
        try {
            await collectionsApi.delete(id);
            setCollections((prev) => prev.filter((c) => c.id !== id));
            onToast('Collection deleted', 'success');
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
                    <h2>Collections</h2>
                    <p className="subtitle">Organize your prompts into groups</p>
                </div>
                <button className="btn btn-primary" onClick={openCreate}>
                    + New Collection
                </button>
            </div>

            {collections.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📁</div>
                    <h3>No collections yet</h3>
                    <p>Create a collection to organize your prompts.</p>
                    <button className="btn btn-primary" onClick={openCreate}>
                        Create Collection
                    </button>
                </div>
            ) : (
                <div className="card-grid">
                    {collections.map((col) => (
                        <div key={col.id} className="card">
                            <div className="card-header">
                                <span className="card-title">{col.name}</span>
                                <span className="collection-badge">
                                    {col.prompt_count} prompt{col.prompt_count !== 1 ? 's' : ''}
                                </span>
                            </div>
                            {col.description && (
                                <p className="card-description">{col.description}</p>
                            )}
                            <div className="card-footer">
                                <Link
                                    to={`/prompts?collection=${col.id}`}
                                    className="btn btn-ghost btn-sm"
                                >
                                    View Prompts →
                                </Link>
                                <div style={{ display: 'flex', gap: 'var(--space-xs)' }}>
                                    <button className="btn btn-secondary btn-sm" onClick={() => openEdit(col)}>
                                        Edit
                                    </button>
                                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(col.id)}>
                                        Delete
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3>{editingId ? 'Edit Collection' : 'New Collection'}</h3>
                            <button className="btn btn-ghost btn-sm" onClick={() => setShowModal(false)}>✕</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            <div className="form-group">
                                <label className="form-label">Name *</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    placeholder="e.g., Marketing Prompts"
                                    value={form.name}
                                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                                    autoFocus
                                />
                            </div>
                            <div className="form-group">
                                <label className="form-label">Description</label>
                                <textarea
                                    className="form-textarea"
                                    placeholder="What kind of prompts belong in this collection?"
                                    value={form.description}
                                    onChange={(e) => setForm({ ...form, description: e.target.value })}
                                    rows={3}
                                    style={{ minHeight: '80px' }}
                                />
                            </div>
                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                                    Cancel
                                </button>
                                <button type="submit" className="btn btn-primary" disabled={saving}>
                                    {saving ? 'Saving...' : editingId ? 'Update' : 'Create'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
