/**
 * Test runner script for profile management tests
 */

import { execSync } from 'child_process';
import { cleanupTestDb, disconnectTestDb } from './db';

async function runTests() {
  console.log('🧪 Running Profile Management Tests...\n');

  try {
    // Setup test database
    console.log('📋 Setting up test database...');
    await cleanupTestDb();
    console.log('✅ Test database cleaned\n');

    // Run unit tests
    console.log('🔬 Running unit tests...');
    try {
      execSync('npm run test:unit', { stdio: 'inherit' });
      console.log('✅ Unit tests passed\n');
    } catch (error) {
      console.log('❌ Unit tests failed\n');
      throw error;
    }

    // Run integration tests
    console.log('🔗 Running integration tests...');
    try {
      execSync('npm run test:integration', { stdio: 'inherit' });
      console.log('✅ Integration tests passed\n');
    } catch (error) {
      console.log('❌ Integration tests failed\n');
      throw error;
    }

    // Run component tests
    console.log('🧩 Running component tests...');
    try {
      execSync('npm run test:components', { stdio: 'inherit' });
      console.log('✅ Component tests passed\n');
    } catch (error) {
      console.log('❌ Component tests failed\n');
      throw error;
    }

    // Run E2E tests
    console.log('🌐 Running end-to-end tests...');
    try {
      execSync('npm run test:e2e', { stdio: 'inherit' });
      console.log('✅ End-to-end tests passed\n');
    } catch (error) {
      console.log('❌ End-to-end tests failed\n');
      throw error;
    }

    console.log('🎉 All tests passed successfully!');

  } catch (error) {
    console.error('💥 Test execution failed:', error);
    process.exit(1);
  } finally {
    // Cleanup
    await disconnectTestDb();
  }
}

// Run tests if this file is executed directly
if (require.main === module) {
  runTests().catch(console.error);
}

export { runTests };