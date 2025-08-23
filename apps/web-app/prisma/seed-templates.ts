import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

// Lexical Editor State Structure for Resume Templates
const resumeTemplates = [
  {
    name: "Modern Tech Resume",
    description: "Clean, modern template perfect for software engineers and tech professionals",
    category: "tech",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 0
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{email}} | {{phoneNumber}} | {{location}}",
                    format: 0
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "link",
                    url: "{{linkedin}}",
                    children: [
                      {
                        type: "text",
                        text: "LinkedIn",
                        format: 0
                      }
                    ]
                  },
                  {
                    type: "text",
                    text: " | ",
                    format: 0
                  },
                  {
                    type: "link",
                    url: "{{github}}",
                    children: [
                      {
                        type: "text",
                        text: "GitHub",
                        format: 0
                      }
                    ]
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "summary",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Professional Summary",
                    format: 1
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{summary}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "skills",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Technical Skills",
                    format: 1
                  }
                ]
              },
              {
                type: "skills-grid",
                children: "{{skills}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "experience",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Work Experience",
                    format: 1
                  }
                ]
              },
              {
                type: "experience-list",
                children: "{{workExperience}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "education",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Education",
                    format: 1
                  }
                ]
              },
              {
                type: "education-list",
                children: "{{education}}"
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "Inter, sans-serif",
      fontSize: "11pt",
      lineHeight: "1.4",
      colors: {
        primary: "#2563eb",
        secondary: "#64748b",
        text: "#1e293b",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "20px",
        paragraphMargin: "8px"
      },
      header: {
        backgroundColor: "#f8fafc",
        padding: "24px",
        borderRadius: "8px",
        marginBottom: "24px"
      }
    }),
    previewImageUrl: "/templates/modern-tech-preview.png"
  },

  {
    name: "Creative Portfolio",
    description: "Eye-catching template for designers, artists, and creative professionals",
    category: "creative",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "creative-header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 1
                  }
                ]
              },
              {
                type: "heading",
                tag: "h3",
                children: [
                  {
                    type: "text",
                    text: "Creative Professional",
                    format: 2
                  }
                ]
              },
              {
                type: "contact-grid",
                children: [
                  {
                    type: "text",
                    text: "{{email}}",
                    format: 0
                  },
                  {
                    type: "text",
                    text: "{{phoneNumber}}",
                    format: 0
                  },
                  {
                    type: "text",
                    text: "{{website}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "two-column-section",
            id: "main-content",
            children: [
              {
                type: "column",
                width: "60%",
                children: [
                  {
                    type: "section-block",
                    id: "about",
                    children: [
                      {
                        type: "heading",
                        tag: "h2",
                        children: [
                          {
                            type: "text",
                            text: "About Me",
                            format: 1
                          }
                        ]
                      },
                      {
                        type: "paragraph",
                        children: [
                          {
                            type: "text",
                            text: "{{summary}}",
                            format: 0
                          }
                        ]
                      }
                    ]
                  },
                  {
                    type: "section-block",
                    id: "experience",
                    children: [
                      {
                        type: "heading",
                        tag: "h2",
                        children: [
                          {
                            type: "text",
                            text: "Experience",
                            format: 1
                          }
                        ]
                      },
                      {
                        type: "creative-experience-list",
                        children: "{{workExperience}}"
                      }
                    ]
                  }
                ]
              },
              {
                type: "column",
                width: "40%",
                children: [
                  {
                    type: "section-block",
                    id: "skills",
                    children: [
                      {
                        type: "heading",
                        tag: "h2",
                        children: [
                          {
                            type: "text",
                            text: "Skills",
                            format: 1
                          }
                        ]
                      },
                      {
                        type: "creative-skills-list",
                        children: "{{skills}}"
                      }
                    ]
                  },
                  {
                    type: "section-block",
                    id: "education",
                    children: [
                      {
                        type: "heading",
                        tag: "h2",
                        children: [
                          {
                            type: "text",
                            text: "Education",
                            format: 1
                          }
                        ]
                      },
                      {
                        type: "compact-education-list",
                        children: "{{education}}"
                      }
                    ]
                  }
                ]
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "Poppins, sans-serif",
      fontSize: "10pt",
      lineHeight: "1.5",
      colors: {
        primary: "#8b5cf6",
        secondary: "#a78bfa",
        accent: "#f59e0b",
        text: "#374151",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "24px",
        paragraphMargin: "12px"
      },
      header: {
        background: "linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%)",
        color: "white",
        padding: "32px",
        textAlign: "center"
      }
    }),
    previewImageUrl: "/templates/creative-portfolio-preview.png"
  },

  {
    name: "Executive Business",
    description: "Professional template for executives, managers, and business leaders",
    category: "business",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "executive-header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 1
                  }
                ]
              },
              {
                type: "divider",
                style: "solid"
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{email}} • {{phoneNumber}} • {{location}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "executive-summary",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "EXECUTIVE SUMMARY",
                    format: 1
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{summary}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "core-competencies",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "CORE COMPETENCIES",
                    format: 1
                  }
                ]
              },
              {
                type: "business-skills-grid",
                columns: 3,
                children: "{{skills}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "professional-experience",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "PROFESSIONAL EXPERIENCE",
                    format: 1
                  }
                ]
              },
              {
                type: "executive-experience-list",
                children: "{{workExperience}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "education-certifications",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "EDUCATION & CERTIFICATIONS",
                    format: 1
                  }
                ]
              },
              {
                type: "two-column-layout",
                children: [
                  {
                    type: "column",
                    children: [
                      {
                        type: "business-education-list",
                        children: "{{education}}"
                      }
                    ]
                  },
                  {
                    type: "column",
                    children: [
                      {
                        type: "certification-list",
                        children: "{{certifications}}"
                      }
                    ]
                  }
                ]
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "Georgia, serif",
      fontSize: "11pt",
      lineHeight: "1.3",
      colors: {
        primary: "#1f2937",
        secondary: "#6b7280",
        accent: "#059669",
        text: "#111827",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "18px",
        paragraphMargin: "6px"
      },
      header: {
        borderBottom: "3px solid #1f2937",
        paddingBottom: "16px",
        marginBottom: "24px"
      }
    }),
    previewImageUrl: "/templates/executive-business-preview.png"
  },

  {
    name: "Academic Research",
    description: "Formal template for academics, researchers, and PhD candidates",
    category: "academic",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "academic-header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 1
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{email}} | {{phoneNumber}} | {{website}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "research-interests",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Research Interests",
                    format: 1
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{summary}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "education",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Education",
                    format: 1
                  }
                ]
              },
              {
                type: "academic-education-list",
                children: "{{education}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "research-experience",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Research Experience",
                    format: 1
                  }
                ]
              },
              {
                type: "academic-experience-list",
                children: "{{workExperience}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "skills",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Technical Skills & Methods",
                    format: 1
                  }
                ]
              },
              {
                type: "academic-skills-list",
                children: "{{skills}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "certifications",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Certifications & Awards",
                    format: 1
                  }
                ]
              },
              {
                type: "academic-certification-list",
                children: "{{certifications}}"
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "Times New Roman, serif",
      fontSize: "12pt",
      lineHeight: "1.15",
      colors: {
        primary: "#000000",
        secondary: "#333333",
        accent: "#000080",
        text: "#000000",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "16px",
        paragraphMargin: "4px"
      },
      header: {
        textAlign: "center",
        marginBottom: "20px",
        paddingBottom: "12px",
        borderBottom: "1px solid #000000"
      }
    }),
    previewImageUrl: "/templates/academic-research-preview.png"
  },

  {
    name: "Minimal Professional",
    description: "Clean, minimal template focusing on content over design",
    category: "tech",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "minimal-header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 0
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{email}} • {{phoneNumber}} • {{github}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "summary",
            children: [
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{summary}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "experience",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Experience",
                    format: 0
                  }
                ]
              },
              {
                type: "minimal-experience-list",
                children: "{{workExperience}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "skills",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Skills",
                    format: 0
                  }
                ]
              },
              {
                type: "inline-skills-list",
                children: "{{skills}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "education",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "Education",
                    format: 0
                  }
                ]
              },
              {
                type: "minimal-education-list",
                children: "{{education}}"
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "system-ui, sans-serif",
      fontSize: "11pt",
      lineHeight: "1.4",
      colors: {
        primary: "#000000",
        secondary: "#666666",
        text: "#000000",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "20px",
        paragraphMargin: "8px"
      },
      header: {
        marginBottom: "24px"
      }
    }),
    previewImageUrl: "/templates/minimal-professional-preview.png"
  },

  {
    name: "Startup Founder",
    description: "Dynamic template for entrepreneurs, startup founders, and innovators",
    category: "business",
    blocks: JSON.stringify({
      root: {
        children: [
          {
            type: "startup-header-block",
            id: "header",
            children: [
              {
                type: "heading",
                tag: "h1",
                children: [
                  {
                    type: "text",
                    text: "{{fullName}}",
                    format: 1
                  }
                ]
              },
              {
                type: "heading",
                tag: "h3",
                children: [
                  {
                    type: "text",
                    text: "Entrepreneur & Innovator",
                    format: 2
                  }
                ]
              },
              {
                type: "contact-badges",
                children: [
                  {
                    type: "badge",
                    text: "{{email}}"
                  },
                  {
                    type: "badge", 
                    text: "{{linkedin}}"
                  },
                  {
                    type: "badge",
                    text: "{{website}}"
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "vision",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "🚀 Vision & Impact",
                    format: 1
                  }
                ]
              },
              {
                type: "paragraph",
                children: [
                  {
                    type: "text",
                    text: "{{summary}}",
                    format: 0
                  }
                ]
              }
            ]
          },
          {
            type: "section-block",
            id: "ventures",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "🏢 Ventures & Leadership",
                    format: 1
                  }
                ]
              },
              {
                type: "startup-experience-list",
                children: "{{workExperience}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "expertise",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "💡 Core Expertise",
                    format: 1
                  }
                ]
              },
              {
                type: "expertise-grid",
                children: "{{skills}}"
              }
            ]
          },
          {
            type: "section-block",
            id: "background",
            children: [
              {
                type: "heading",
                tag: "h2",
                children: [
                  {
                    type: "text",
                    text: "🎓 Background",
                    format: 1
                  }
                ]
              },
              {
                type: "startup-education-list",
                children: "{{education}}"
              }
            ]
          }
        ],
        direction: "ltr",
        format: "",
        indent: 0,
        type: "root",
        version: 1
      }
    }),
    globalStyles: JSON.stringify({
      fontFamily: "Inter, sans-serif",
      fontSize: "11pt",
      lineHeight: "1.5",
      colors: {
        primary: "#3b82f6",
        secondary: "#6366f1",
        accent: "#f59e0b",
        text: "#1f2937",
        background: "#ffffff"
      },
      spacing: {
        sectionMargin: "28px",
        paragraphMargin: "12px"
      },
      header: {
        background: "linear-gradient(135deg, #3b82f6 0%, #6366f1 100%)",
        color: "white",
        padding: "28px",
        borderRadius: "12px",
        marginBottom: "32px"
      }
    }),
    previewImageUrl: "/templates/startup-founder-preview.png"
  }
];

async function main() {
  console.log('🌱 Seeding resume templates...');

  // Clear existing templates
  await prisma.resumeTemplate.deleteMany({});
  console.log('🗑️  Cleared existing templates');

  // Create new templates
  for (const template of resumeTemplates) {
    await prisma.resumeTemplate.create({
      data: {
        ...template,
        isPublic: true,
        isActive: true,
        usageCount: 0
      }
    });
    console.log(`✅ Created template: ${template.name}`);
  }

  console.log(`🎉 Successfully seeded ${resumeTemplates.length} resume templates!`);
}

main()
  .then(async () => {
    await prisma.$disconnect();
  })
  .catch(async (e) => {
    console.error('❌ Error seeding templates:', e);
    await prisma.$disconnect();
    process.exit(1);
  });