import { $createParagraphNode, $createTextNode, $getRoot, $getSelection, $isRangeSelection } from 'lexical';
import { $createHeadingNode, $createQuoteNode, type HeadingTagType } from '@lexical/rich-text';
import { $createListItemNode, $createListNode, type ListType } from '@lexical/list';
import { $createCodeNode } from '@lexical/code';

export function $createResumeSection(title: string, level: 1 | 2 | 3 = 2) {
  const root = $getRoot();
  
  // Create heading
  const headingNode = $createHeadingNode(`h${level}` as HeadingTagType);
  headingNode.append($createTextNode(title));
  
  // Create empty paragraph for content
  const paragraphNode = $createParagraphNode();
  paragraphNode.append($createTextNode(''));
  
  root.append(headingNode, paragraphNode);
  
  return { headingNode, paragraphNode };
}

export function $insertBlockAfterSelection(blockType: 'heading' | 'paragraph' | 'list' | 'quote' | 'code', options?: {
  headingLevel?: 1 | 2 | 3;
  listType?: 'bullet' | 'number';
}) {
  const selection = $getSelection();
  
  if (!$isRangeSelection(selection)) {
    return;
  }

  let newNode;
  
  switch (blockType) {
    case 'heading':
      newNode = $createHeadingNode(`h${options?.headingLevel ?? 2}` as HeadingTagType);
      newNode.append($createTextNode(''));
      break;
    case 'list':
      newNode = $createListNode(options?.listType === 'number' ? 'number' : 'bullet');
      const listItem = $createListItemNode();
      listItem.append($createTextNode(''));
      newNode.append(listItem);
      break;
    case 'quote':
      newNode = $createQuoteNode();
      newNode.append($createTextNode(''));
      break;
    case 'code':
      newNode = $createCodeNode();
      newNode.append($createTextNode(''));
      break;
    default:
      newNode = $createParagraphNode();
      newNode.append($createTextNode(''));
      break;
  }

  selection.insertNodes([newNode]);
  
  return newNode;
}

export function $convertResumeDataToLexical(resumeContent: any) {
  const root = $getRoot();
  root.clear();
  
  // Create personal info section
  if (resumeContent.personalInfo) {
    const nameHeading = $createHeadingNode('h1');
    nameHeading.append($createTextNode(resumeContent.personalInfo.fullName || ''));
    root.append(nameHeading);
    
    if (resumeContent.personalInfo.email || resumeContent.personalInfo.phoneNumber) {
      const contactParagraph = $createParagraphNode();
      const contactInfo = [
        resumeContent.personalInfo.email,
        resumeContent.personalInfo.phoneNumber,
        resumeContent.personalInfo.location
      ].filter(Boolean).join(' • ');
      contactParagraph.append($createTextNode(contactInfo));
      root.append(contactParagraph);
    }
    
    if (resumeContent.personalInfo.summary) {
      const summaryHeading = $createHeadingNode('h2');
      summaryHeading.append($createTextNode('Professional Summary'));
      root.append(summaryHeading);
      
      const summaryParagraph = $createParagraphNode();
      summaryParagraph.append($createTextNode(resumeContent.personalInfo.summary));
      root.append(summaryParagraph);
    }
  }
  
  // Create work experience section
  if (resumeContent.workExperience?.length) {
    const expHeading = $createHeadingNode('h2');
    expHeading.append($createTextNode('Work Experience'));
    root.append(expHeading);
    
    resumeContent.workExperience.forEach((exp: any) => {
      const jobHeading = $createHeadingNode('h3');
      jobHeading.append($createTextNode(`${exp.position} at ${exp.company}`));
      root.append(jobHeading);
      
      if (exp.startDate || exp.endDate) {
        const dateParagraph = $createParagraphNode();
        const dates = `${exp.startDate ? new Date(exp.startDate).toLocaleDateString() : ''} - ${
          exp.isCurrent ? 'Present' : exp.endDate ? new Date(exp.endDate).toLocaleDateString() : ''
        }`;
        dateParagraph.append($createTextNode(dates));
        root.append(dateParagraph);
      }
      
      if (exp.description) {
        const descParagraph = $createParagraphNode();
        descParagraph.append($createTextNode(exp.description));
        root.append(descParagraph);
      }
      
      if (exp.achievements?.length) {
        const list = $createListNode('bullet');
        exp.achievements.forEach((achievement: string) => {
          const listItem = $createListItemNode();
          listItem.append($createTextNode(achievement));
          list.append(listItem);
        });
        root.append(list);
      }
    });
  }
  
  // Create education section
  if (resumeContent.education?.length) {
    const eduHeading = $createHeadingNode('h2');
    eduHeading.append($createTextNode('Education'));
    root.append(eduHeading);
    
    resumeContent.education.forEach((edu: any) => {
      const degreeHeading = $createHeadingNode('h3');
      degreeHeading.append($createTextNode(`${edu.degree || ''} ${edu.fieldOfStudy || ''}`));
      root.append(degreeHeading);
      
      const schoolParagraph = $createParagraphNode();
      schoolParagraph.append($createTextNode(edu.institution));
      root.append(schoolParagraph);
      
      if (edu.startDate || edu.endDate) {
        const dateParagraph = $createParagraphNode();
        const dates = `${edu.startDate ? new Date(edu.startDate).toLocaleDateString() : ''} - ${
          edu.isCurrent ? 'Present' : edu.endDate ? new Date(edu.endDate).toLocaleDateString() : ''
        }`;
        dateParagraph.append($createTextNode(dates));
        root.append(dateParagraph);
      }
    });
  }
  
  // Create skills section
  if (resumeContent.skills?.length) {
    const skillsHeading = $createHeadingNode('h2');
    skillsHeading.append($createTextNode('Skills'));
    root.append(skillsHeading);
    
    // Group skills by category
    const skillsByCategory = resumeContent.skills.reduce((acc: any, skill: any) => {
      const category = skill.category || 'General';
      if (!acc[category]) acc[category] = [];
      acc[category].push(skill.name);
      return acc;
    }, {});
    
    Object.entries(skillsByCategory).forEach(([category, skills]) => {
      const categoryParagraph = $createParagraphNode();
      categoryParagraph.append($createTextNode(`${category}: ${(skills as string[]).join(', ')}`));
      root.append(categoryParagraph);
    });
  }
  
  // Create certifications section
  if (resumeContent.certifications?.length) {
    const certHeading = $createHeadingNode('h2');
    certHeading.append($createTextNode('Certifications'));
    root.append(certHeading);
    
    const list = $createListNode('bullet');
    resumeContent.certifications.forEach((cert: any) => {
      const listItem = $createListItemNode();
      const certText = `${cert.name} - ${cert.issuer}${cert.issueDate ? ` (${new Date(cert.issueDate).getFullYear()})` : ''}`;
      listItem.append($createTextNode(certText));
      list.append(listItem);
    });
    root.append(list);
  }
}

export function $convertLexicalToPlainText(editorState: any): string {
  // This would convert the Lexical state to plain text for search/indexing
  // For now, return empty string - this would need more complex implementation
  return '';
}