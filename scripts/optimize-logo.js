#!/usr/bin/env node

const sharp = require('sharp');
const fs = require('fs');
const path = require('path');

const sourceImage = path.join(__dirname, '../apps/web-app/public/agent-cv-logo-7.png');
const outputDir = path.join(__dirname, '../apps/web-app/public/logos');

// Ensure output directory exists
if (!fs.existsSync(outputDir)) {
  fs.mkdirSync(outputDir, { recursive: true });
}

async function optimizeLogos() {
  console.log('🤖 Optimizing Agent CV logos...');
  
  // Main logo variants
  const variants = [
    { name: 'agent-cv-logo.png', width: 512, height: 512, quality: 90 },
    { name: 'agent-cv-logo-sm.png', width: 128, height: 128, quality: 85 },
    { name: 'agent-cv-logo-xs.png', width: 64, height: 64, quality: 85 }
  ];
  
  // Favicon variants
  const favicons = [
    { name: 'favicon-32x32.png', size: 32 },
    { name: 'favicon-16x16.png', size: 16 },
    { name: 'apple-touch-icon.png', size: 180 },
    { name: 'android-chrome-192x192.png', size: 192 },
    { name: 'android-chrome-512x512.png', size: 512 }
  ];
  
  try {
    // Generate main logo variants
    for (const variant of variants) {
      await sharp(sourceImage)
        .resize(variant.width, variant.height, { 
          fit: 'contain',
          background: { r: 0, g: 0, b: 0, alpha: 0 }
        })
        .png({ quality: variant.quality, compressionLevel: 9 })
        .toFile(path.join(outputDir, variant.name));
      
      console.log(`✅ Generated ${variant.name}`);
    }
    
    // Generate favicons
    for (const favicon of favicons) {
      await sharp(sourceImage)
        .resize(favicon.size, favicon.size, { 
          fit: 'contain',
          background: { r: 0, g: 0, b: 0, alpha: 0 }
        })
        .png({ quality: 90, compressionLevel: 9 })
        .toFile(path.join(outputDir, favicon.name));
      
      console.log(`✅ Generated ${favicon.name}`);
    }
    
    // Generate ICO favicon
    await sharp(sourceImage)
      .resize(32, 32, { 
        fit: 'contain',
        background: { r: 0, g: 0, b: 0, alpha: 0 }
      })
      .png()
      .toFile(path.join(outputDir, 'favicon.png'));
    
    console.log('✅ Generated favicon.png');
    console.log('🎉 Logo optimization complete!');
    
    // Show file sizes
    console.log('\n📊 File sizes:');
    const files = fs.readdirSync(outputDir);
    for (const file of files) {
      const filePath = path.join(outputDir, file);
      const stats = fs.statSync(filePath);
      const sizeKB = Math.round(stats.size / 1024);
      console.log(`   ${file}: ${sizeKB}KB`);
    }
    
  } catch (error) {
    console.error('❌ Error optimizing logos:', error);
  }
}

// Check if sharp is available
try {
  require('sharp');
  optimizeLogos();
} catch (error) {
  console.log('📦 Installing sharp for image optimization...');
  console.log('Run: npm install sharp --save-dev');
  console.log('Then run this script again.');
}