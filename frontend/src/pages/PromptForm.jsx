/**
 * PromptForm page — create or edit a prompt.
 * Live variable extraction from template as you type.
 */

import { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { promptsApi, collectionsApi, tagsApi } from '../services/api';

export default function PromptForm({ onToast }) {
    const { id } = useParams();
    const navigate = useNavigate();
    const isEditing = Boolean(id);

    const [form, setForm] = useState({
        title: '',
        description: '',
        template: '',
        collection_id: '',
        tag_ids: [],
        is_favorite: false,
        change_note: '',
    });
    const [collections, setCollections] = useState([]);
    const [tags, setTags] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [errors, setErrors] = useState({});

    // Live variable extraction from template
    const extractedVars = useMemo(() => {
        if (!form.template) return [];
        const matches = form.template.match(/\{\{\s*([a-zA-Z_]\w*)\s*\}\}/g) || [];
        const vars = matches.map((m) => m.replace(/\{|\}|\s/g, ''));
        return [...new Set(vars)].sort();
    }, [form.template]);

    useEffect(() => {
        loadFormData();
    }, [id]);

    async function loadFormData() {
        try {
            const [colData, tagData] = await Promise.all([
                collectionsApi.list(),
                tagsApi.list(),
            ]);
            setCollections(colData);
            setTags(tagData);

            if (isEditing) {
                const prompt = await promptsApi.get(id);
                setForm({
                    title: prompt.title,
                    description: prompt.description || '',
                    template: prompt.template,
                    collection_id: prompt.collection_id || '',
                    tag_ids: prompt.tags?.map((t) => t.id) || [],
                    is_favorite: prompt.is_favorite,
                    change_note: '',
                });
            }
        } catch (err) {
            onToast(err.message, 'error');
        } finally {
            setLoading(false);
        }
    }

    function updateField(field, value) {
        setForm((prev) => ({ ...prev, [field]: value }));
        setErrors((prev) => ({ ...prev, [field]: undefined }));
    }

    function toggleTag(tagId) {
        setForm((prev) => ({
            ...prev,
            tag_ids: prev.tag_ids.includes(tagId)
                ? prev.tag_ids.filter((id) => id !== tagId)
                : [...prev.tag_ids, tagId],
        }));
    }

    function validate() {
        const errs = {};
        if (!form.title.trim()) errs.title = 'Title is required';
        if (!form.template.trim()) errs.template = 'Template is required';
        if (form.title.length > 150) errs.title = 'Title must be 150 characters or less';
        setErrors(errs);
        return Object.keys(errs).length === 0;
    }

    async function handleSubmit(e) {
        e.preventDefault();
        if (!validate()) return;

        setSaving(true);
        try {
            const payload = {
                title: form.title.trim(),
                description: form.description.trim(),
                template: form.template,
                collection_id: form.collection_id ? Number(form.collection_id) : null,
                tag_ids: form.tag_ids,
                is_favorite: form.is_favorite,
            };

            if (isEditing) {
                payload.change_note = form.change_note;
                const updated = await promptsApi.update(id, payload);
                onToast('Prompt updated successfully', 'success');
                navigate(`/prompts/${updated.id}`);
            } else {
                const created = await promptsApi.create(payload);
                onToast('Prompt created successfully', 'success');
                navigate(`/prompts/${created.id}`);
            }
        } catch (err) {
            if (err.errors) {
                setErrors(err.errors);
            }
            onToast(err.message, 'error');
        } finally {
            setSaving(false);
        }
    }

    if (loading) {
        return <div className="loading-spinner"><div className="spinner" /></div>;
    }

    return (
        <div>
            <div className="page-header">
                <div>
                    <Link to="/prompts" className="btn btn-ghost btn-sm" style={{ marginBottom: 'var(--space-xs)' }}>← Back</Link>
                    <h2>{isEditing ? 'Edit Prompt' : 'Create New Prompt'}</h2>
                </div>
            </div>

            <form onSubmit={handleSubmit}>
                <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 'var(--space-xl)' }}>
                    {/* Left column — main form */}
                    <div>
                        <div className="form-group">
                            <label className="form-label">Title *</label>
                            <input
                                type="text"
                                className="form-input"
                                placeholder="e.g., Blog Post Generator"
                                value={form.title}
                                onChange={(e) => updateField('title', e.target.value)}
                            />
                            {errors.title && <p className="form-error">{errors.title}</p>}
                        </div>

                        <div className="form-group">
                            <label className="form-label">Description</label>
                            <input
                                type="text"
                                className="form-input"
                                placeholder="Brief description of what this prompt does"
                                value={form.description}
                                onChange={(e) => updateField('description', e.target.value)}
                            />
                        </div>

                        <div className="form-group">
                            <label className="form-label">
                                Template *
                                <span style={{ fontWeight: 400, color: 'var(--text-muted)', marginLeft: 'var(--space-sm)' }}>
                                    Use {'{{variable_name}}'} for placeholders
                                </span>
                            </label>
                            <textarea
                                className="form-textarea"
                                placeholder={"Write a {{tone}} blog post about {{topic}}.\n\nTarget audience: {{audience}}"}
                                value={form.template}
                                onChange={(e) => updateField('template', e.target.value)}
                                rows={10}
                            />
                            {errors.template && <p className="form-error">{errors.template}</p>}
                        </div>

                        {isEditing && (
                            <div className="form-group">
                                <label className="form-label">Change Note</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    placeholder="What changed in this version?"
                                    value={form.change_note}
                                    onChange={(e) => updateField('change_note', e.target.value)}
                                />
                            </div>
                        )}
                    </div>

                    {/* Right column — metadata */}
                    <div>
                        {/* Live variable preview */}
                        <div className="card" style={{ marginBottom: 'var(--space-lg)' }}>
                            <h4 style={{ fontWeight: 600, fontSize: 'var(--font-size-sm)', marginBottom: 'var(--space-md)' }}>
                                Detected Variables ({extractedVars.length})
                            </h4>
                            {extractedVars.length > 0 ? (
                                <div className="variables-list">
                                    {extractedVars.map((v) => (
                                        <span key={v} className="variable-chip">{`{{${v}}}`}</span>
                                    ))}
                                </div>
                            ) : (
                                <p style={{ color: 'var(--text-muted)', fontSize: 'var(--font-size-sm)' }}>
                                    Type {'{{variable}}'} in the template to add variables.
                                </p>
                            )}
                        </div>

                        {/* Collection */}
                        <div className="form-group">
                            <label className="form-label">Collection</label>
                            <select
                                className="form-select"
                                value={form.collection_id}
                                onChange={(e) => updateField('collection_id', e.target.value)}
                            >
                                <option value="">No collection</option>
                                {collections.map((col) => (
                                    <option key={col.id} value={col.id}>{col.name}</option>
                                ))}
                            </select>
                        </div>

                        {/* Tags */}
                        <div className="form-group">
                            <label className="form-label">Tags</label>
                            <div className="tag-list">
                                {tags.map((tag) => (
                                    <button
                                        key={tag.id}
                                        type="button"
                                        className="tag-badge"
                                        onClick={() => toggleTag(tag.id)}
                                        style={{
                                            cursor: 'pointer',
                                            borderColor: tag.color + '40',
                                            color: form.tag_ids.includes(tag.id) ? 'white' : tag.color,
                                            background: form.tag_ids.includes(tag.id) ? tag.color : tag.color + '15',
                                        }}
                                    >
                                        {tag.name}
                                    </button>
                                ))}
                                {tags.length === 0 && (
                                    <p style={{ color: 'var(--text-muted)', fontSize: 'var(--font-size-sm)' }}>
                                        No tags yet. Create tags from the API.
                                    </p>
                                )}
                            </div>
                        </div>

                        {/* Favorite */}
                        <div className="form-group">
                            <label style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-sm)', cursor: 'pointer' }}>
                                <input
                                    type="checkbox"
                                    checked={form.is_favorite}
                                    onChange={(e) => updateField('is_favorite', e.target.checked)}
                                />
                                <span className="form-label" style={{ margin: 0 }}>Mark as Favorite</span>
                            </label>
                        </div>
                    </div>
                </div>

                {/* Submit */}
                <div style={{ display: 'flex', gap: 'var(--space-sm)', marginTop: 'var(--space-lg)' }}>
                    <button type="submit" className="btn btn-primary" disabled={saving}>
                        {saving ? 'Saving...' : isEditing ? 'Update Prompt' : 'Create Prompt'}
                    </button>
                    <Link to="/prompts" className="btn btn-secondary">Cancel</Link>
                </div>
            </form>
        </div>
    );
}
