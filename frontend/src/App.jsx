/**
 * App root — routing and top-level state (toast notifications).
 */

import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Toast from './components/Toast';
import Dashboard from './pages/Dashboard';
import PromptsList from './pages/PromptsList';
import PromptDetail from './pages/PromptDetail';
import PromptForm from './pages/PromptForm';
import Collections from './pages/Collections';
import { useToast } from './hooks/useToast';

export default function App() {
    const { toasts, show, dismiss } = useToast();

    return (
        <BrowserRouter>
            <Toast toasts={toasts} onDismiss={dismiss} />
            <Layout>
                <Routes>
                    <Route path="/" element={<Dashboard onToast={show} />} />
                    <Route path="/prompts" element={<PromptsList onToast={show} />} />
                    <Route path="/prompts/new" element={<PromptForm onToast={show} />} />
                    <Route path="/prompts/:id" element={<PromptDetail onToast={show} />} />
                    <Route path="/prompts/:id/edit" element={<PromptForm onToast={show} />} />
                    <Route path="/collections" element={<Collections onToast={show} />} />
                </Routes>
            </Layout>
        </BrowserRouter>
    );
}
