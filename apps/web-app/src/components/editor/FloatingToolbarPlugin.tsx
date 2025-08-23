"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useLexicalComposerContext } from "@lexical/react/LexicalComposerContext";
import {
  $getSelection,
  $isRangeSelection,
  FORMAT_TEXT_COMMAND,
  type RangeSelection,
} from "lexical";
import { $isLinkNode, TOGGLE_LINK_COMMAND } from "@lexical/link";
import { mergeRegister } from "@lexical/utils";

import { 
  Bold, 
  Italic, 
  Underline, 
  Link2, 
  MoreHorizontal 
} from "lucide-react";

function positionEditorElement(element: HTMLElement, rect: DOMRect) {
  // Simple positioning relative to viewport
  element.style.top = `${rect.top - 50}px`;
  element.style.left = `${rect.left + rect.width / 2 - element.offsetWidth / 2}px`;
}

export function FloatingToolbarPlugin() {
  const [editor] = useLexicalComposerContext();
  const [isText, setIsText] = useState(false);
  const [isBold, setIsBold] = useState(false);
  const [isItalic, setIsItalic] = useState(false);
  const [isUnderline, setIsUnderline] = useState(false);
  const [isLink, setIsLink] = useState(false);
  const [isStrikethrough, setIsStrikethrough] = useState(false);
  
  const toolbarRef = useRef<HTMLDivElement>(null);

  const updateToolbar = useCallback(() => {
    const selection = $getSelection();
    const toolbarElement = toolbarRef.current;
    const nativeSelection = window.getSelection();

    if (toolbarElement === null) {
      return;
    }

    toolbarElement.style.opacity = "0";
    toolbarElement.style.top = "-1000px";

    if (
      $isRangeSelection(selection) &&
      nativeSelection &&
      !nativeSelection.isCollapsed &&
      nativeSelection.rangeCount !== 0
    ) {
      const domRange = nativeSelection.getRangeAt(0);
      const rect = domRange.getBoundingClientRect();

      if (rect.top !== 0 && rect.left !== 0) {
        toolbarElement.style.opacity = "1";
        positionEditorElement(toolbarElement, rect);
        
        // Update button states
        setIsBold(selection.hasFormat("bold"));
        setIsItalic(selection.hasFormat("italic"));
        setIsUnderline(selection.hasFormat("underline"));
        setIsStrikethrough(selection.hasFormat("strikethrough"));

        // Check if selection contains a link
        const node = selection.anchor.getNode();
        const parent = node.getParent();
        setIsLink($isLinkNode(parent) || $isLinkNode(node));
        
        setIsText(true);
      }
    } else {
      setIsText(false);
    }
  }, []);

  useEffect(() => {
    const unregister = mergeRegister(
      editor.registerUpdateListener(({ editorState }) => {
        editorState.read(() => {
          updateToolbar();
        });
      }),
      editor.registerCommand(
        FORMAT_TEXT_COMMAND,
        () => {
          updateToolbar();
          return false;
        },
        1,
      ),
    );

    return unregister;
  }, [editor, updateToolbar]);

  const handleFormatText = (format: 'bold' | 'italic' | 'underline' | 'strikethrough') => {
    editor.dispatchCommand(FORMAT_TEXT_COMMAND, format);
  };

  const handleInsertLink = () => {
    if (!isLink) {
      const url = prompt("Enter URL:");
      if (url) {
        editor.dispatchCommand(TOGGLE_LINK_COMMAND, url);
      }
    } else {
      editor.dispatchCommand(TOGGLE_LINK_COMMAND, null);
    }
  };

  if (!isText) {
    return null;
  }

  return (
    <div
      ref={toolbarRef}
      className="absolute z-50 bg-gray-900 text-white rounded-lg shadow-lg px-2 py-1 flex items-center gap-1 opacity-0 pointer-events-auto"
      style={{
        top: -1000,
        left: 0,
      }}
    >
      <button
        type="button"
        className={`p-2 rounded hover:bg-gray-700 transition-colors ${
          isBold ? 'bg-gray-700 text-blue-300' : ''
        }`}
        onClick={() => handleFormatText('bold')}
        title="Bold (Ctrl+B)"
      >
        <Bold className="w-4 h-4" />
      </button>
      
      <button
        type="button"
        className={`p-2 rounded hover:bg-gray-700 transition-colors ${
          isItalic ? 'bg-gray-700 text-blue-300' : ''
        }`}
        onClick={() => handleFormatText('italic')}
        title="Italic (Ctrl+I)"
      >
        <Italic className="w-4 h-4" />
      </button>
      
      <button
        type="button"
        className={`p-2 rounded hover:bg-gray-700 transition-colors ${
          isUnderline ? 'bg-gray-700 text-blue-300' : ''
        }`}
        onClick={() => handleFormatText('underline')}
        title="Underline (Ctrl+U)"
      >
        <Underline className="w-4 h-4" />
      </button>

      <div className="w-px h-4 bg-gray-600 mx-1" />
      
      <button
        type="button"
        className={`p-2 rounded hover:bg-gray-700 transition-colors ${
          isLink ? 'bg-gray-700 text-blue-300' : ''
        }`}
        onClick={handleInsertLink}
        title={isLink ? "Remove Link" : "Add Link"}
      >
        <Link2 className="w-4 h-4" />
      </button>

      <button
        type="button"
        className="p-2 rounded hover:bg-gray-700 transition-colors"
        title="More options"
      >
        <MoreHorizontal className="w-4 h-4" />
      </button>
    </div>
  );
}