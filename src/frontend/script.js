document.addEventListener('alpine:init', () => {
    Alpine.data('appData', () => ({
        // State
        isConnected: false,
        currentView: 'home', // 'home' or 'settings'
        isThinking: false,

        // Settings State
        models: [],
        selectedModel: '',

        // Chat State
        chatInput: '',
        messages: [],

        init() {
            window.addEventListener('pywebviewready', () => {
                this.checkConnection();
                this.fetchModels();
                this.checkForUpdates();
            });
            if (window.pywebview) {
                this.checkConnection();
                this.fetchModels();
                this.checkForUpdates();
            }
        },

        async checkForUpdates() {
            if (!this.isConnected) return;
            try {
                const res = await window.pywebview.api.check_for_app_updates();
                if (res.update_available) {
                    const confirmUpdate = confirm("A new version (" + res.latest_version + ") is available! Would you like to update now?");
                    if (confirmUpdate) {
                        alert("Downloading update... the app will automatically restart shortly.");
                        await window.pywebview.api.trigger_app_update(res.download_url);
                    }
                }
            } catch (e) {
                console.error("Update check failed", e);
            }
        },

        async checkConnection() {
            try {
                await window.pywebview.api.test_connection();
                this.isConnected = true;
            } catch (error) {
                this.isConnected = false;
                console.error('Connection error:', error);
            }
        },

        async fetchModels() {
            if (!this.isConnected) return;
            try {
                console.log("Fetching local models...");
                const modelList = await window.pywebview.api.get_local_models();
                if (modelList && Array.isArray(modelList)) {
                    this.models = modelList;
                    if (this.models.length > 0 && !this.selectedModel) {
                        this.selectedModel = this.models[0]; // Auto-select first
                    }
                }
            } catch (e) {
                console.error("Failed to fetch models", e);
            }
        },

        saveSettings() {
            console.log("Selected model changed to: ", this.selectedModel);
            // In a fuller app, we might persist this to a local config file via python
        },

        autoFillPrompt(text) {
            this.chatInput = text;
            document.getElementById('chatInputBox').focus();
        },

        async sendMessage() {
            const text = this.chatInput.trim();
            if (!text || this.isThinking || !this.isConnected) return;

            // 1. Add User Message to UI
            this.messages.push({ role: 'user', content: text });
            this.chatInput = '';
            this.isThinking = true;
            this.scrollToBottom();

            try {
                // 2. Send to Backend
                const response = await window.pywebview.api.handle_chat_message(text, this.selectedModel);

                // 3. Add Assistant Response to UI
                this.messages.push({ role: 'assistant', content: response });
            } catch (err) {
                console.error(err);
                this.messages.push({ role: 'assistant', content: "Sorry, I encountered an error processing that request." });
            } finally {
                this.isThinking = false;
                this.scrollToBottom();
            }
        },

        scrollToBottom() {
            setTimeout(() => {
                const container = document.getElementById('chatContainer');
                if (container) {
                    container.scrollTop = container.scrollHeight;
                }
            }, 50);
        },

        async forceGC() {
            if (!this.isConnected) return;
            try {
                await window.pywebview.api.force_garbage_collection();
                console.log("Memory optimized.");
            } catch (err) {
                console.error(err);
            }
        }
    }));
});
