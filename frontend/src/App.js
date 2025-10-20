import React, { useState, useRef, useEffect } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import { Send, Upload, FileText, Image, Bot, User, Trash2, Download, Menu, X } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import DocumentUpload from './components/DocumentUpload';
import ChatHistory from './components/ChatHistory';
import { sendMessage, sendMessageWithFiles, uploadDocument } from './services/api';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const [chatHistory, setChatHistory] = useState([]);
  const [currentView, setCurrentView] = useState('chat'); // 'chat', 'upload', 'history'
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Load chat history from localStorage
    const savedHistory = localStorage.getItem('chatHistory');
    if (savedHistory) {
      setChatHistory(JSON.parse(savedHistory));
    }
  }, []);

  const handleSendMessage = async (message, attachedFiles = []) => {
    if (!message.trim() && attachedFiles.length === 0) return;

    // Show attached files in user message
    let displayContent = message;
    if (attachedFiles.length > 0) {
      const fileList = attachedFiles.map(file => `📎 ${file.name}`).join('\n');
      displayContent = message ? `${message}\n\n${fileList}` : fileList;
    }

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: displayContent,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      let response;
      
      if (attachedFiles.length > 0) {
        // If files are attached, upload them first and then send the message
        response = await sendMessageWithFiles(message, attachedFiles, sessionId);
      } else {
        // Regular message without files
        response = await sendMessage({
          message,
          session_id: sessionId,
          include_images: true,
        });
      }

      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: response.response,
        sources: response.sources,
        reasoning: response.reasoning,
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, assistantMessage]);
      setSessionId(response.session_id);

      // Update chat history
      const newHistoryEntry = {
        sessionId: response.session_id,
        title: message.substring(0, 50) + (message.length > 50 ? '...' : ''),
        lastMessage: response.response.substring(0, 100) + (response.response.length > 100 ? '...' : ''),
        timestamp: new Date().toISOString(),
        messageCount: messages.length + 2,
      };

      setChatHistory(prev => {
        const updated = [newHistoryEntry, ...prev.filter(h => h.sessionId !== response.session_id)];
        localStorage.setItem('chatHistory', JSON.stringify(updated));
        return updated;
      });

    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleUploadDocument = async (file) => {
    setIsLoading(true);
    
    try {
      const response = await uploadDocument(file);
      toast.success(`Document uploaded successfully! ${response.pages_processed} pages processed.`);
      setShowUpload(false);
    } catch (error) {
      console.error('Error uploading document:', error);
      toast.error('Failed to upload document. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setSessionId(null);
    toast.success('Chat cleared');
  };

  const loadChatSession = (historyEntry) => {
    // In a real app, you'd load the full conversation from the server
    // For now, we'll just create a new session
    setMessages([]);
    setSessionId(historyEntry.sessionId);
    setCurrentView('chat');
    setSidebarOpen(false);
    toast.success(`Loaded chat session: ${historyEntry.title}`);
  };

  const exportChat = () => {
    const chatData = {
      sessionId,
      messages,
      timestamp: new Date().toISOString(),
    };

    const blob = new Blob([JSON.stringify(chatData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat-export-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    toast.success('Chat exported successfully!');
  };

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <Toaster position="top-right" />
      
      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <nav className={`toc-sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-canela text-xl font-bold text-slate-800">Multimodal RAG</h3>
            <button
              onClick={toggleSidebar}
              className="lg:hidden p-2 hover:bg-gray-100 rounded-lg"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
          
          <button
            className={`toc-link text-left w-full ${currentView === 'chat' ? 'active' : ''}`}
            onClick={() => { setCurrentView('chat'); setSidebarOpen(false); }}
          >
            <Bot className="inline h-4 w-4 mr-2" />
            Chat Interface
          </button>
          <button
            className={`toc-link text-left w-full ${currentView === 'upload' ? 'active' : ''}`}
            onClick={() => { setCurrentView('upload'); setSidebarOpen(false); }}
          >
            <Upload className="inline h-4 w-4 mr-2" />
            Document Upload
          </button>
          <button
            className={`toc-link text-left w-full ${currentView === 'history' ? 'active' : ''}`}
            onClick={() => { setCurrentView('history'); setSidebarOpen(false); }}
          >
            <FileText className="inline h-4 w-4 mr-2" />
            Chat History
          </button>
        </div>

        <div className="mt-8 pt-8 border-t border-slate-200">
          <p className="text-sm text-slate-500">Advanced Multimodal RAG System</p>
          <p className="text-xs text-slate-400 mt-2">Powered by Gemini 2.5 Flash Lite & Weaviate</p>
        </div>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        {/* Header */}
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center space-x-4">
                <button
                  onClick={toggleSidebar}
                  className="lg:hidden p-2 hover:bg-gray-100 rounded-lg"
                >
                  <Menu className="h-5 w-5" />
                </button>
                <Bot className="h-8 w-8 text-blue-600" />
                <h1 className="text-xl font-semibold text-gray-900">
                  Advanced Multimodal RAG
                </h1>
              </div>
              
              <div className="flex items-center space-x-2">
                {currentView === 'chat' && messages.length > 0 && (
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={exportChat}
                      className="p-2 text-gray-600 hover:text-gray-900 transition-colors"
                      title="Export Chat"
                    >
                      <Download className="h-4 w-4" />
                    </button>
                    <button
                      onClick={clearChat}
                      className="p-2 text-gray-600 hover:text-red-600 transition-colors"
                      title="Clear Chat"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="px-4 sm:px-6 lg:px-8 py-8">
          {currentView === 'chat' && (
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              sessionId={sessionId}
            />
          )}
          
          {currentView === 'upload' && (
            <DocumentUpload
              onUpload={handleUploadDocument}
              isLoading={isLoading}
            />
          )}
          
          {currentView === 'history' && (
            <ChatHistory
              history={chatHistory}
              onLoadSession={loadChatSession}
            />
          )}
        </div>
      </main>
    </div>
  );
}

export default App;