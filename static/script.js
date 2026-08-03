document.addEventListener('DOMContentLoaded', () => {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatMessages = document.getElementById('chat-messages');
    const themeToggleBtn = document.getElementById('theme-toggle');
    
    // Conversation history
    let history = [];

    // Theme logic
    const toggleTheme = () => {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        // Update icon
        themeToggleBtn.innerHTML = newTheme === 'dark' 
            ? '<i class="fa-solid fa-sun"></i>' 
            : '<i class="fa-solid fa-moon"></i>';
    };

    // Load saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.setAttribute('data-theme', savedTheme);
        themeToggleBtn.innerHTML = savedTheme === 'dark' 
            ? '<i class="fa-solid fa-sun"></i>' 
            : '<i class="fa-solid fa-moon"></i>';
    } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.documentElement.setAttribute('data-theme', 'dark');
        themeToggleBtn.innerHTML = '<i class="fa-solid fa-sun"></i>';
    }

    themeToggleBtn.addEventListener('click', toggleTheme);

    // Scroll to bottom
    const scrollToBottom = () => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    };

    // Add message to UI
    const addMessage = (content, role) => {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', role);
        
        let avatarHtml = '';
        if (role === 'assistant') {
            avatarHtml = '<div class="avatar"><i class="fa-solid fa-robot"></i></div>';
        }
        
        // For assistant messages, we might receive HTML from the backend (like the maps link or menu buttons)
        const isHtml = role === 'assistant' && (content.includes('<a ') || content.includes('<button') || content.includes('<br>'));
        
        messageDiv.innerHTML = `
            ${avatarHtml}
            <div class="message-content">${isHtml ? content : escapeHTML(content)}</div>
        `;
        
        chatMessages.appendChild(messageDiv);
        scrollToBottom();
    };

    // Show typing indicator
    const showTyping = () => {
        const typingDiv = document.createElement('div');
        typingDiv.classList.add('message', 'assistant', 'typing');
        typingDiv.id = 'typing-indicator';
        typingDiv.innerHTML = `
            <div class="avatar"><i class="fa-solid fa-robot"></i></div>
            <div class="message-content">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        scrollToBottom();
    };

    // Remove typing indicator
    const removeTyping = () => {
        const typingDiv = document.getElementById('typing-indicator');
        if (typingDiv) {
            typingDiv.remove();
        }
    };

    // Escape HTML to prevent XSS
    const escapeHTML = (str) => {
        return str.replace(/[&<>'"]/g, 
            tag => ({
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                "'": '&#39;',
                '"': '&quot;'
            }[tag])
        );
    };

    // Handle form submit
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const message = userInput.value.trim();
        if (!message) return;
        
        // Disable input
        userInput.value = '';
        userInput.disabled = true;
        document.getElementById('send-btn').disabled = true;
        
        // Add user message to UI
        addMessage(message, 'user');
        showTyping();
        
        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    history: history
                })
            });
            
            const data = await response.json();
            
            removeTyping();
            
            if (response.ok) {
                addMessage(data.response, 'assistant');
                // Update history
                history.push({ role: 'user', content: message });
                history.push({ role: 'assistant', content: data.response });
            } else {
                addMessage('Sorry, I encountered an error. Please try again.', 'assistant');
                console.error(data.error);
            }
            
        } catch (error) {
            removeTyping();
            addMessage('Network error. Please check your connection.', 'assistant');
            console.error(error);
        } finally {
            // Enable input
            userInput.disabled = false;
            document.getElementById('send-btn').disabled = false;
            userInput.focus();
        }
    });
    
    // Function to send a message programmatically
    const sendMessage = (text) => {
        userInput.value = text;
        const submitEvent = new Event('submit', {
            'bubbles': true,
            'cancelable': true
        });
        chatForm.dispatchEvent(submitEvent);
    };

    // Handle sidebar buttons
    const navLinks = document.querySelectorAll('.nav-links a');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            const actionText = link.textContent.replace(/\s+/g, ' ').trim();
            if (actionText.includes('Appointment')) {
                sendMessage("I'd like to book an appointment with a doctor.");
            } else if (actionText.includes('Specialist')) {
                sendMessage("Can you show me the list of available specialists and doctors?");
            } else if (actionText.includes('Emergency')) {
                sendMessage("What is the emergency contact number?");
            } else if (actionText.includes('Ambulance')) {
                sendMessage("I need an ambulance, what is the contact number?");
            }
        });
    });

    // Handle quick reply buttons
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.quick-reply-btn');
        if (!btn) return;

        const action = btn.getAttribute('data-action');
        const label = btn.innerText.trim();

        if (action) {
            sendMessage(action);
        } else if (/emergency|ambulance/i.test(label)) {
            sendMessage("What is the emergency contact number?");
        } else if (/book appointment|appointment/i.test(label)) {
            sendMessage("I'd like to book an appointment with a doctor.");
        } else if (/specialist/i.test(label)) {
            sendMessage("Can you show me the list of available specialists and doctors?");
        } else {
            sendMessage(label);
        }
    });

    // Clear chat function (exposed to window for onclick)
    window.clearChat = () => {
        if(confirm('Are you sure you want to clear the chat?')) {
            history = [];
            chatMessages.innerHTML = `
                <div class="message assistant welcome">
                    <div class="avatar"><i class="fa-solid fa-robot"></i></div>
                    <div class="message-content">
                        Hello! I'm MedAssist, the AI Support Assistant for ABC Multi-Speciality Hospital in Dindigul. How can I help you today?
                        <div class="quick-replies" style="margin-top: 15px; display: flex; flex-wrap: wrap; gap: 8px;">
                            <button class="quick-reply-btn" style="background: var(--bg-main); border: 1px solid var(--primary); color: var(--primary); padding: 5px 12px; border-radius: 15px; cursor: pointer; font-size: 0.9rem;">I have a fever</button>
                            <button class="quick-reply-btn" style="background: var(--bg-main); border: 1px solid var(--primary); color: var(--primary); padding: 5px 12px; border-radius: 15px; cursor: pointer; font-size: 0.9rem;">Book Appointment</button>
                            <button class="quick-reply-btn" style="background: var(--bg-main); border: 1px solid var(--primary); color: var(--primary); padding: 5px 12px; border-radius: 15px; cursor: pointer; font-size: 0.9rem;">Specialists</button>
                            <button class="quick-reply-btn" style="background: var(--bg-main); border: 1px solid var(--primary); color: var(--primary); padding: 5px 12px; border-radius: 15px; cursor: pointer; font-size: 0.9rem;">Emergency / Ambulance</button>
                        </div>
                    </div>
                </div>
            `;
        }
    };
});
