"use client";

import { useCallback, useEffect, useState } from "react";
import { LexicalComposer } from "@lexical/react/LexicalComposer";
import { RichTextPlugin } from "@lexical/react/LexicalRichTextPlugin";
import { ContentEditable } from "@lexical/react/LexicalContentEditable";
import { LexicalErrorBoundary } from "@lexical/react/LexicalErrorBoundary";
import { HistoryPlugin } from "@lexical/react/LexicalHistoryPlugin";
import { ListPlugin } from "@lexical/react/LexicalListPlugin";
import { LinkPlugin } from "@lexical/react/LexicalLinkPlugin";
import { OnChangePlugin } from "@lexical/react/LexicalOnChangePlugin";
import { useLexicalComposerContext } from "@lexical/react/LexicalComposerContext";
import { $getRoot, $createParagraphNode, type EditorState } from "lexical";

import { editorConfig } from "~/lib/editor/lexical-config";
import { $convertResumeDataToLexical } from "~/lib/editor/lexical-utils";
import { api } from "~/trpc/react";

import { SlashCommandPlugin } from "./SlashCommandPlugin";
import { FloatingToolbarPlugin } from "./FloatingToolbarPlugin";

interface LexicalResumeEditorProps {
  resumeId: string;
  initialContent?: any;
  templateStyles?: string;
  onAutoSave?: (editorState: string) => void;
  readOnly?: boolean;
}

function InitializeEditorPlugin({ initialContent }: { initialContent?: any }) {
  const [editor] = useLexicalComposerContext();

  useEffect(() => {
    if (initialContent) {
      editor.update(() => {
        $convertResumeDataToLexical(initialContent);
      });
    } else {
      // Initialize with empty state
      editor.update(() => {
        const root = $getRoot();
        if (root.isEmpty()) {
          const paragraph = $createParagraphNode();
          root.append(paragraph);
        }
      });
    }
  }, [editor, initialContent]);

  return null;
}

function AutoSavePlugin({ 
  resumeId, 
  onAutoSave 
}: { 
  resumeId: string; 
  onAutoSave?: (editorState: string) => void; 
}) {
  const autoSaveMutation = api.resume.autoSave.useMutation();
  
  const handleAutoSave = useCallback(
    (editorState: EditorState) => {
      const serializedState = JSON.stringify(editorState.toJSON());
      
      // Call external handler if provided
      if (onAutoSave) {
        onAutoSave(serializedState);
      }

      // Save to backend with debouncing
      const timeoutId = setTimeout(() => {
        autoSaveMutation.mutate({
          id: resumeId,
          editorState: serializedState,
        });
      }, 2000); // 2 second debounce

      return () => clearTimeout(timeoutId);
    },
    [resumeId, autoSaveMutation, onAutoSave]
  );

  return <OnChangePlugin onChange={handleAutoSave} />;
}

export function LexicalResumeEditor({
  resumeId,
  initialContent,
  templateStyles,
  onAutoSave,
  readOnly = false,
}: LexicalResumeEditorProps) {
  const [isEditorReady, setIsEditorReady] = useState(false);

  const config = {
    ...editorConfig,
    editable: !readOnly,
  };

  return (
    <div className={`relative ${templateStyles || ''}`}>
      <LexicalComposer initialConfig={config}>
        <div className="relative">
          <RichTextPlugin
            contentEditable={
              <ContentEditable
                className={`
                  relative outline-none min-h-[800px] p-8 
                  ${readOnly ? 'cursor-default' : 'cursor-text'}
                  focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50 rounded-lg
                  prose prose-sm max-w-none
                  prose-headings:text-gray-900 
                  prose-p:text-gray-700 prose-p:leading-relaxed
                  prose-ul:text-gray-700 prose-ol:text-gray-700
                  prose-strong:text-gray-900
                  ${templateStyles || 'bg-white border border-gray-200'}
                `}
                style={{
                  fontSize: '14px',
                  lineHeight: '1.5',
                }}
              />
            }
            placeholder={
              <div className="absolute top-8 left-8 text-gray-400 pointer-events-none">
                {readOnly 
                  ? "Resume content..."
                  : "Start typing your resume, or type '/' for commands..."
                }
              </div>
            }
            ErrorBoundary={LexicalErrorBoundary}
          />
          
          {/* Plugins */}
          <HistoryPlugin />
          <ListPlugin />
          <LinkPlugin />
          
          {!readOnly && (
            <>
              <SlashCommandPlugin />
              <FloatingToolbarPlugin />
              <AutoSavePlugin resumeId={resumeId} onAutoSave={onAutoSave} />
            </>
          )}
          
          <InitializeEditorPlugin initialContent={initialContent} />
        </div>
      </LexicalComposer>

      {/* Auto-save status indicator */}
      {!readOnly && (
        <div className="absolute bottom-4 right-4 text-xs text-gray-500">
          Auto-save enabled
        </div>
      )}
    </div>
  );
}

export default LexicalResumeEditor;