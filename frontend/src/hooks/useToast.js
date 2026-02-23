/**
 * Custom hook for toast notifications.
 * Provides show/dismiss functionality with auto-dismiss.
 */

import { useState, useCallback, useRef } from 'react';

let toastIdCounter = 0;

export function useToast() {
    const [toasts, setToasts] = useState([]);
    const timersRef = useRef({});

    const dismiss = useCallback((id) => {
        clearTimeout(timersRef.current[id]);
        delete timersRef.current[id];
        setToasts((prev) => prev.filter((t) => t.id !== id));
    }, []);

    const show = useCallback((message, type = 'success', duration = 3000) => {
        const id = ++toastIdCounter;
        setToasts((prev) => [...prev, { id, message, type }]);

        timersRef.current[id] = setTimeout(() => {
            dismiss(id);
        }, duration);

        return id;
    }, [dismiss]);

    return { toasts, show, dismiss };
}
