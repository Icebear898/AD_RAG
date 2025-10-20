import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Image, File, X, CheckCircle, AlertCircle } from 'lucide-react';

const DocumentUpload = ({ onUpload, isLoading }) => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [dragActive, setDragActive] = useState(false);

  const onDrop = useCallback((acceptedFiles) => {
    const newFiles = acceptedFiles.map(file => ({
      id: Date.now() + Math.random(),
      file,
      status: 'pending',
      progress: 0,
    }));
    
    setUploadedFiles(prev => [...prev, ...newFiles]);
    
    // Upload files
    newFiles.forEach(fileObj => {
      uploadFile(fileObj);
    });
  }, []);

  const uploadFile = async (fileObj) => {
    try {
      setUploadedFiles(prev => 
        prev.map(f => 
          f.id === fileObj.id 
            ? { ...f, status: 'uploading', progress: 50 }
            : f
        )
      );

      await onUpload(fileObj.file);

      setUploadedFiles(prev => 
        prev.map(f => 
          f.id === fileObj.id 
            ? { ...f, status: 'completed', progress: 100 }
            : f
        )
      );

      // Remove completed files after 3 seconds
      setTimeout(() => {
        setUploadedFiles(prev => prev.filter(f => f.id !== fileObj.id));
      }, 3000);

    } catch (error) {
      setUploadedFiles(prev => 
        prev.map(f => 
          f.id === fileObj.id 
            ? { ...f, status: 'error', progress: 0 }
            : f
        )
      );
    }
  };

  const removeFile = (fileId) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
  };

  const getFileIcon = (fileType) => {
    if (fileType.startsWith('image/')) {
      return <Image className="h-8 w-8 text-blue-500" />;
    } else if (fileType === 'application/pdf') {
      return <FileText className="h-8 w-8 text-red-500" />;
    } else {
      return <File className="h-8 w-8 text-gray-500" />;
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-500" />;
      case 'uploading':
        return <div className="h-5 w-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />;
      default:
        return <div className="h-5 w-5 border-2 border-gray-300 rounded-full" />;
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'],
      'application/pdf': ['.pdf'],
      'text/*': ['.txt', '.md'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxSize: 50 * 1024 * 1024, // 50MB
    multiple: true,
  });

  return (
    <div className="max-w-6xl mx-auto pt-10">
      <div className="card">
        <div className="text-center mb-12">
          <div className="w-24 h-24 bg-gradient-to-br from-blue-100 to-cyan-100 rounded-2xl shadow-xl flex items-center justify-center mx-auto mb-6">
            <Upload className="h-12 w-12 text-blue-600" />
          </div>
          <h2 className="text-3xl font-bold text-gray-900 mb-4 font-canela">
            Upload Documents
          </h2>
          <p className="text-lg text-gray-600 max-w-3xl mx-auto leading-relaxed">
            Upload images, PDFs, and other documents to build your comprehensive multimodal knowledge base. 
            The system will process and index the content for intelligent search and retrieval using advanced AI.
          </p>
        </div>

        {/* Dropzone */}
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors cursor-pointer ${
            isDragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-gray-400'
          } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          <input {...getInputProps()} disabled={isLoading} />
          <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          {isDragActive ? (
            <p className="text-lg text-primary-600">Drop the files here...</p>
          ) : (
            <div>
              <p className="text-lg text-gray-600 mb-2">
                Drag and drop files here, or click to select files
              </p>
              <p className="text-sm text-gray-500">
                Supports: Images (PNG, JPG, GIF), PDFs, Text files, Word documents
              </p>
              <p className="text-sm text-gray-500">Max file size: 50MB</p>
            </div>
          )}
        </div>

        {/* File List */}
        {uploadedFiles.length > 0 && (
          <div className="mt-8">
            <h3 className="text-lg font-medium text-gray-900 mb-4">
              Uploaded Files
            </h3>
            <div className="space-y-3">
              {uploadedFiles.map((fileObj) => (
                <div
                  key={fileObj.id}
                  className="flex items-center justify-between p-4 bg-gray-50 rounded-lg border"
                >
                  <div className="flex items-center space-x-3">
                    {getFileIcon(fileObj.file.type)}
                    <div>
                      <p className="font-medium text-gray-900">
                        {fileObj.file.name}
                      </p>
                      <p className="text-sm text-gray-500">
                        {formatFileSize(fileObj.file.size)}
                      </p>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    <div className="flex items-center space-x-2">
                      {getStatusIcon(fileObj.status)}
                      <span className="text-sm text-gray-600">
                        {fileObj.status === 'uploading' && `${fileObj.progress}%`}
                        {fileObj.status === 'completed' && 'Completed'}
                        {fileObj.status === 'error' && 'Error'}
                        {fileObj.status === 'pending' && 'Pending'}
                      </span>
                    </div>
                    
                    {fileObj.status === 'completed' && (
                      <button
                        onClick={() => removeFile(fileObj.id)}
                        className="text-gray-400 hover:text-gray-600"
                      >
                        <X className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Supported Formats */}
        <div className="mt-8 p-6 bg-blue-50 rounded-lg">
          <h3 className="text-lg font-medium text-blue-900 mb-3">
            Supported Document Types
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h4 className="font-medium text-blue-800 mb-2">Images</h4>
              <p className="text-sm text-blue-700">
                PNG, JPG, JPEG, GIF, BMP, WebP - Visual content, charts, diagrams, scanned documents
              </p>
            </div>
            <div>
              <h4 className="font-medium text-blue-800 mb-2">Documents</h4>
              <p className="text-sm text-blue-700">
                PDF, TXT, MD, DOC, DOCX - Text documents, reports, articles
              </p>
            </div>
          </div>
          <div className="mt-4 p-3 bg-blue-100 rounded border border-blue-200">
            <p className="text-sm text-blue-800">
              <strong>Note:</strong> The system will automatically extract text from images using OCR, 
              identify tables and charts, and create searchable embeddings for all content types.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DocumentUpload;
