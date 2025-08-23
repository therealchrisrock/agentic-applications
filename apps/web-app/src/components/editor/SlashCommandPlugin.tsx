"use client";

import { useCallback, useEffect, useState } from "react";
import { useLexicalComposerContext } from "@lexical/react/LexicalComposerContext";
import {
  $getSelection,
  $isRangeSelection,
  COMMAND_PRIORITY_LOW,
  KEY_ARROW_DOWN_COMMAND,
  KEY_ARROW_UP_COMMAND,
  KEY_ENTER_COMMAND,
  KEY_ESCAPE_COMMAND,
  KEY_TAB_COMMAND,
  TextNode,
} from "lexical";
import { mergeRegister } from "@lexical/utils";

import { $insertBlockAfterSelection, $createResumeSection } from "~/lib/editor/lexical-utils";
import { type SlashCommand } from "~/lib/editor/lexical-config";

import { 
  FileText, 
  Heading1, 
  Heading2, 
  Heading3, 
  List, 
  ListOrdered, 
  Quote, 
  Code,
  Briefcase,
  GraduationCap,
  Award,
  Wrench
} from "lucide-react";

const SLASH_COMMANDS: SlashCommand[] = [
  {
    title: "Heading 1",
    description: "Large section title",
    keywords: ["heading", "h1", "title", "large"],
    icon: "H1",
    command: () => $insertBlockAfterSelection("heading", { headingLevel: 1 }),
  },
  {
    title: "Heading 2", 
    description: "Medium section heading",
    keywords: ["heading", "h2", "subtitle", "medium"],
    icon: "H2",
    command: () => $insertBlockAfterSelection("heading", { headingLevel: 2 }),
  },
  {
    title: "Heading 3",
    description: "Small section heading", 
    keywords: ["heading", "h3", "small"],
    icon: "H3",
    command: () => $insertBlockAfterSelection("heading", { headingLevel: 3 }),
  },
  {
    title: "Text",
    description: "Plain text paragraph",
    keywords: ["text", "paragraph", "p"],
    icon: "P",
    command: () => $insertBlockAfterSelection("paragraph"),
  },
  {
    title: "Bullet List",
    description: "Bulleted list",
    keywords: ["list", "bullet", "ul", "unordered"],
    icon: "UL",
    command: () => $insertBlockAfterSelection("list", { listType: "bullet" }),
  },
  {
    title: "Numbered List",
    description: "Numbered list",
    keywords: ["list", "number", "ol", "ordered", "numbered"],
    icon: "OL",
    command: () => $insertBlockAfterSelection("list", { listType: "number" }),
  },
  {
    title: "Quote",
    description: "Quote block",
    keywords: ["quote", "blockquote", "citation"],
    icon: "Q",
    command: () => $insertBlockAfterSelection("quote"),
  },
  {
    title: "Code",
    description: "Code block",
    keywords: ["code", "programming", "snippet"],
    icon: "CODE",
    command: () => $insertBlockAfterSelection("code"),
  },
  {
    title: "Work Experience",
    description: "Add work experience section",
    keywords: ["work", "experience", "job", "employment", "career"],
    icon: "WORK",
    command: () => $createResumeSection("Work Experience", 2),
  },
  {
    title: "Education",
    description: "Add education section",
    keywords: ["education", "school", "university", "degree", "study"],
    icon: "EDU",
    command: () => $createResumeSection("Education", 2),
  },
  {
    title: "Skills",
    description: "Add skills section",
    keywords: ["skills", "abilities", "competencies", "technical"],
    icon: "SKILLS",
    command: () => $createResumeSection("Skills", 2),
  },
  {
    title: "Certifications",
    description: "Add certifications section",
    keywords: ["certifications", "certificates", "awards", "credentials"],
    icon: "CERT",
    command: () => $createResumeSection("Certifications", 2),
  },
];

function CommandMenuItem({ 
  command, 
  isSelected, 
  onClick 
}: { 
  command: SlashCommand; 
  isSelected: boolean; 
  onClick: () => void;
}) {
  const getIcon = (iconType: string) => {
    switch (iconType) {
      case "H1": return <Heading1 className="w-4 h-4" />;
      case "H2": return <Heading2 className="w-4 h-4" />;
      case "H3": return <Heading3 className="w-4 h-4" />;
      case "P": return <FileText className="w-4 h-4" />;
      case "UL": return <List className="w-4 h-4" />;
      case "OL": return <ListOrdered className="w-4 h-4" />;
      case "Q": return <Quote className="w-4 h-4" />;
      case "CODE": return <Code className="w-4 h-4" />;
      case "WORK": return <Briefcase className="w-4 h-4" />;
      case "EDU": return <GraduationCap className="w-4 h-4" />;
      case "SKILLS": return <Wrench className="w-4 h-4" />;
      case "CERT": return <Award className="w-4 h-4" />;
      default: return <FileText className="w-4 h-4" />;
    }
  };

  return (
    <div
      className={`
        flex items-center gap-3 px-3 py-2 cursor-pointer rounded-lg text-sm
        ${isSelected 
          ? 'bg-blue-50 text-blue-900 border-l-2 border-blue-500' 
          : 'hover:bg-gray-50 text-gray-700'
        }
      `}
      onClick={onClick}
    >
      <div className="text-gray-400">
        {getIcon(command.icon)}
      </div>
      <div className="flex-1">
        <div className="font-medium">{command.title}</div>
        <div className="text-xs text-gray-500">{command.description}</div>
      </div>
    </div>
  );
}

export function SlashCommandPlugin() {
  const [editor] = useLexicalComposerContext();
  const [queryString, setQueryString] = useState<string | null>(null);
  const [selectedIndex, setSelectedIndex] = useState(0);

  const filteredCommands = queryString
    ? SLASH_COMMANDS.filter(command =>
        command.title.toLowerCase().includes(queryString.toLowerCase()) ||
        command.description.toLowerCase().includes(queryString.toLowerCase()) ||
        command.keywords.some(keyword => 
          keyword.toLowerCase().includes(queryString.toLowerCase())
        )
      )
    : SLASH_COMMANDS;

  const executeCommand = useCallback((commandIndex: number) => {
    const command = filteredCommands[commandIndex];
    if (command) {
      editor.update(() => {
        command.command();
      });
      setQueryString(null);
      setSelectedIndex(0);
    }
  }, [editor, filteredCommands]);

  useEffect(() => {
    const removeListener = mergeRegister(
      editor.registerUpdateListener(({ editorState }) => {
        editorState.read(() => {
          const selection = $getSelection();
          
          if (!$isRangeSelection(selection) || !selection.isCollapsed()) {
            setQueryString(null);
            return;
          }

          const node = selection.anchor.getNode();
          
          if (node instanceof TextNode) {
            const textContent = node.getTextContent();
            const anchorOffset = selection.anchor.offset;
            
            // Look for slash command
            const beforeText = textContent.slice(0, anchorOffset);
            const match = beforeText.match(/\/([a-zA-Z]*)$/);
            
            if (match && match[0] === beforeText) {
              setQueryString(match[1] || "");
              setSelectedIndex(0);
            } else {
              setQueryString(null);
            }
          } else {
            setQueryString(null);
          }
        });
      }),

      editor.registerCommand(
        KEY_ARROW_DOWN_COMMAND,
        () => {
          if (queryString !== null) {
            setSelectedIndex(prev => 
              prev < filteredCommands.length - 1 ? prev + 1 : prev
            );
            return true;
          }
          return false;
        },
        COMMAND_PRIORITY_LOW,
      ),

      editor.registerCommand(
        KEY_ARROW_UP_COMMAND,
        () => {
          if (queryString !== null) {
            setSelectedIndex(prev => prev > 0 ? prev - 1 : 0);
            return true;
          }
          return false;
        },
        COMMAND_PRIORITY_LOW,
      ),

      editor.registerCommand(
        KEY_ENTER_COMMAND,
        () => {
          if (queryString !== null) {
            executeCommand(selectedIndex);
            return true;
          }
          return false;
        },
        COMMAND_PRIORITY_LOW,
      ),

      editor.registerCommand(
        KEY_TAB_COMMAND,
        () => {
          if (queryString !== null) {
            executeCommand(selectedIndex);
            return true;
          }
          return false;
        },
        COMMAND_PRIORITY_LOW,
      ),

      editor.registerCommand(
        KEY_ESCAPE_COMMAND,
        () => {
          if (queryString !== null) {
            setQueryString(null);
            setSelectedIndex(0);
            return true;
          }
          return false;
        },
        COMMAND_PRIORITY_LOW,
      ),
    );

    return removeListener;
  }, [editor, queryString, filteredCommands.length, selectedIndex, executeCommand]);

  if (queryString === null) {
    return null;
  }

  return (
    <div className="absolute z-50 w-80 bg-white border border-gray-200 rounded-lg shadow-lg max-h-80 overflow-y-auto">
      <div className="p-2">
        <div className="text-xs text-gray-500 px-3 py-1 border-b border-gray-100 mb-1">
          Type to search commands
        </div>
        
        {filteredCommands.length === 0 ? (
          <div className="px-3 py-2 text-sm text-gray-500">
            No commands found
          </div>
        ) : (
          <div className="space-y-1">
            {filteredCommands.map((command, index) => (
              <CommandMenuItem
                key={command.title}
                command={command}
                isSelected={index === selectedIndex}
                onClick={() => executeCommand(index)}
              />
            ))}
          </div>
        )}

        <div className="text-xs text-gray-400 px-3 py-2 border-t border-gray-100 mt-2">
          ↑↓ navigate • ↵ select • esc close
        </div>
      </div>
    </div>
  );
}