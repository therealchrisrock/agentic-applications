import type { InitialConfigType } from '@lexical/react/LexicalComposer';
import { HeadingNode, QuoteNode } from '@lexical/rich-text';
import { ListNode, ListItemNode } from '@lexical/list';
import { CodeNode, CodeHighlightNode } from '@lexical/code';
import { LinkNode } from '@lexical/link';

const theme = {
  heading: {
    h1: 'text-2xl font-bold text-gray-900 mb-4',
    h2: 'text-xl font-semibold text-gray-900 mb-3',
    h3: 'text-lg font-medium text-gray-900 mb-2',
  },
  paragraph: 'text-sm text-gray-700 leading-relaxed mb-2',
  list: {
    nested: {
      listitem: 'list-none',
    },
    ol: 'list-decimal list-inside ml-4 space-y-1',
    ul: 'list-disc list-inside ml-4 space-y-1',
  },
  listitem: 'text-sm text-gray-700',
  quote: 'border-l-4 border-gray-300 pl-4 italic text-gray-600 my-4',
  code: 'bg-gray-100 px-2 py-1 rounded font-mono text-sm',
  codeHighlight: {
    atrule: 'text-purple-600',
    attr: 'text-blue-600',
    boolean: 'text-orange-600',
    builtin: 'text-purple-600',
    cdata: 'text-gray-600',
    char: 'text-green-600',
    class: 'text-blue-600',
    'class-name': 'text-blue-600',
    comment: 'text-gray-500',
    constant: 'text-orange-600',
    deleted: 'text-red-600',
    doctype: 'text-gray-600',
    entity: 'text-orange-600',
    function: 'text-blue-600',
    important: 'text-red-600',
    inserted: 'text-green-600',
    keyword: 'text-purple-600',
    namespace: 'text-blue-600',
    number: 'text-orange-600',
    operator: 'text-gray-700',
    prolog: 'text-gray-600',
    property: 'text-blue-600',
    punctuation: 'text-gray-700',
    regex: 'text-green-600',
    selector: 'text-green-600',
    string: 'text-green-600',
    symbol: 'text-orange-600',
    tag: 'text-red-600',
    url: 'text-blue-600',
    variable: 'text-orange-600',
  },
  text: {
    bold: 'font-semibold',
    italic: 'italic',
    underline: 'underline',
    strikethrough: 'line-through',
  },
  link: 'text-blue-600 underline cursor-pointer hover:text-blue-800',
};

export const editorConfig: InitialConfigType = {
  namespace: 'ResumeEditor',
  theme,
  onError: (error: Error) => {
    console.error('Lexical error:', error);
  },
  nodes: [
    HeadingNode,
    QuoteNode,
    ListNode,
    ListItemNode,
    CodeNode,
    CodeHighlightNode,
    LinkNode,
  ],
};

export interface ResumeBlockType {
  id: string;
  type: 'heading' | 'text' | 'list' | 'separator' | 'experience' | 'education' | 'skills';
  content?: string;
  level?: 1 | 2 | 3; // For headings
  items?: string[]; // For lists
}

export interface SlashCommand {
  title: string;
  description: string;
  keywords: string[];
  icon: string;
  command: () => void;
}