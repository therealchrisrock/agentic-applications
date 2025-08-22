/**
 * End-to-end tests for profile creation flow
 */

import { test, expect } from '@playwright/test';

test.describe('Profile Creation Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Mock authentication for testing
    await page.goto('/');
    
    // Assume user is logged in for these tests
    // In a real scenario, you'd set up proper auth mocking
    await page.evaluate(() => {
      // Mock session storage or authentication state
      localStorage.setItem('test-user', JSON.stringify({
        id: 'test-user-123',
        name: 'Test User',
        email: 'test@example.com'
      }));
    });
  });

  test('complete profile creation wizard flow', async ({ page }) => {
    await page.goto('/profile/setup');

    // Step 1: Personal Information
    await expect(page.getByText('Personal Info')).toBeVisible();
    await expect(page.getByText('1')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Fill personal information
    await page.fill('input[name="fullName"]', 'John Doe');
    await page.fill('input[name="email"]', 'john.doe@example.com');
    await page.fill('input[name="phoneNumber"]', '+1-555-0123');
    await page.fill('input[name="location"]', 'San Francisco, CA');
    await page.fill('input[name="website"]', 'https://johndoe.com');
    await page.fill('input[name="linkedin"]', 'https://linkedin.com/in/johndoe');
    await page.fill('input[name="github"]', 'https://github.com/johndoe');
    await page.fill('textarea[name="summary"]', 'Experienced software engineer with 5+ years in full-stack development.');

    // Continue to next step
    await page.click('text=Continue to Education');

    // Step 2: Education
    await expect(page.getByText('Education')).toBeVisible();
    await expect(page.getByText('2')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Add education entry
    await page.click('text=Add Education');
    await page.fill('input[placeholder*="institution"]', 'Stanford University');
    await page.fill('input[placeholder*="Bachelor of Science"]', 'Bachelor of Science');
    await page.fill('input[placeholder*="Computer Science"]', 'Computer Science');
    await page.fill('input[type="month"]:first-of-type', '2018-09');
    await page.fill('input[type="month"]:last-of-type', '2022-06');
    await page.fill('input[placeholder*="3.8/4.0"]', '3.8');
    await page.fill('textarea[placeholder*="describe your studies"]', 'Focused on algorithms, data structures, and software engineering principles.');

    // Continue to next step
    await page.click('text=Continue to Work Experience');

    // Step 3: Work Experience
    await expect(page.getByText('Work Experience')).toBeVisible();
    await expect(page.getByText('3')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Add work experience
    await page.click('text=Add Experience');
    await page.fill('input[placeholder*="company"]', 'Google');
    await page.fill('input[placeholder*="position"]', 'Software Engineer');
    await page.fill('input[placeholder*="Mountain View"]', 'Mountain View, CA');
    await page.fill('input[type="month"]:first-of-type', '2022-07');
    await page.check('text=I currently work here');
    await page.fill('textarea[placeholder*="describe your role"]', 'Developing and maintaining search algorithms for web search.');
    await page.fill('textarea[placeholder*="achievements"]', 'Improved search result relevance by 15% through algorithm optimization.');

    // Continue to next step
    await page.click('text=Continue to Skills');

    // Step 4: Skills
    await expect(page.getByText('Skills')).toBeVisible();
    await expect(page.getByText('4')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Add technical skills
    await page.fill('input[placeholder*="JavaScript"]', 'Python');
    await page.selectOption('select:has-text("Technical")', 'technical');
    await page.selectOption('select:has-text("Intermediate")', 'advanced');
    await page.click('text=Add Skill');

    await page.fill('input[placeholder*="JavaScript"]', 'TypeScript');
    await page.selectOption('select:has-text("Technical")', 'technical');
    await page.selectOption('select:has-text("Intermediate")', 'advanced');
    await page.click('text=Add Skill');

    await page.fill('input[placeholder*="JavaScript"]', 'React');
    await page.selectOption('select:has-text("Technical")', 'technical');
    await page.selectOption('select:has-text("Intermediate")', 'expert');
    await page.click('text=Add Skill');

    // Add soft skill
    await page.fill('input[placeholder*="JavaScript"]', 'Leadership');
    await page.selectOption('select:has-text("Technical")', 'soft');
    await page.selectOption('select:has-text("Intermediate")', 'intermediate');
    await page.click('text=Add Skill');

    // Verify skills were added
    await expect(page.getByText('Technical Skills (3)')).toBeVisible();
    await expect(page.getByText('Soft Skills (1)')).toBeVisible();

    // Continue to next step
    await page.click('text=Continue to Certifications');

    // Step 5: Certifications
    await expect(page.getByText('Certifications')).toBeVisible();
    await expect(page.getByText('5')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Add certification
    await page.click('text=Add Certification');
    await page.fill('input[placeholder*="AWS Certified"]', 'AWS Solutions Architect - Associate');
    await page.fill('input[placeholder*="Amazon Web Services"]', 'Amazon Web Services');
    await page.fill('input[type="month"]:first-of-type', '2023-03');
    await page.fill('input[type="month"]:last-of-type', '2026-03');
    await page.fill('input[placeholder*="License number"]', 'AWS-SAA-12345');
    await page.fill('input[placeholder*="https://"]', 'https://aws.amazon.com/verification/aws-saa-12345');

    // Continue to review
    await page.click('text=Review Profile');

    // Step 6: Review
    await expect(page.getByText('Review')).toBeVisible();
    await expect(page.getByText('6')).toHaveClass(/bg-blue-600/); // Active step indicator
    
    // Verify completion percentage is high
    const completionText = await page.textContent('[data-testid="completion-percentage"]') || 
                          await page.textContent('text=/\\d+%/') ||
                          await page.textContent(':has-text("%")');
    
    // Should be over 80% with all this information
    expect(completionText).toMatch(/[89]\d%|100%/);

    // Verify profile data is displayed correctly
    await expect(page.getByText('John Doe')).toBeVisible();
    await expect(page.getByText('john.doe@example.com')).toBeVisible();
    await expect(page.getByText('Stanford University')).toBeVisible();
    await expect(page.getByText('Google')).toBeVisible();
    await expect(page.getByText('Python, TypeScript, React')).toBeVisible();
    await expect(page.getByText('AWS Solutions Architect')).toBeVisible();

    // Complete profile creation
    await page.click('text=Complete Setup');

    // Should redirect to profile dashboard
    await expect(page).toHaveURL('/profile');
    await expect(page.getByText('John Doe')).toBeVisible();
    await expect(page.getByText(/\d+% Complete/)).toBeVisible();
  });

  test('handles validation errors gracefully', async ({ page }) => {
    await page.goto('/profile/setup');

    // Try to continue without filling required fields
    await page.click('text=Continue to Education');

    // Should prevent navigation due to required fields
    // The form should show validation errors
    await expect(page.getByText('Personal Info')).toBeVisible();
    
    // Fill only name but not email
    await page.fill('input[name="fullName"]', 'John Doe');
    await page.click('text=Continue to Education');

    // Should still prevent navigation
    await expect(page.getByText('Personal Info')).toBeVisible();

    // Fill required email field
    await page.fill('input[name="email"]', 'john@example.com');
    await page.click('text=Continue to Education');

    // Now should be able to proceed
    await expect(page.getByText('Education')).toBeVisible();
  });

  test('allows skipping optional sections', async ({ page }) => {
    await page.goto('/profile/setup');

    // Fill minimal personal info
    await page.fill('input[name="fullName"]', 'Jane Smith');
    await page.fill('input[name="email"]', 'jane@example.com');
    await page.click('text=Continue to Education');

    // Skip education
    await expect(page.getByText('No education entries yet')).toBeVisible();
    await page.click('text=Continue to Work Experience');

    // Skip work experience
    await expect(page.getByText('No work experience entries yet')).toBeVisible();
    await page.click('text=Continue to Skills');

    // Skip skills
    await expect(page.getByText('No skills added yet')).toBeVisible();
    await page.click('text=Continue to Certifications');

    // Skip certifications
    await expect(page.getByText('No certifications added yet')).toBeVisible();
    await page.click('text=Review Profile');

    // Should show lower completion percentage
    const completionText = await page.textContent('text=/\\d+%/');
    expect(completionText).toMatch(/[1-4]\d%/); // Should be less than 50%

    // Still allow profile creation
    await page.click('text=Complete Setup');
    await expect(page).toHaveURL('/profile');
  });

  test('can navigate backward through wizard steps', async ({ page }) => {
    await page.goto('/profile/setup');

    // Fill personal info and go forward
    await page.fill('input[name="fullName"]', 'Test User');
    await page.fill('input[name="email"]', 'test@example.com');
    await page.click('text=Continue to Education');

    // Add education and go forward
    await page.click('text=Add Education');
    await page.fill('input[placeholder*="institution"]', 'Test University');
    await page.click('text=Continue to Work Experience');

    // Go back to education
    await page.click('text=Previous');
    await expect(page.getByText('Education')).toBeVisible();
    await expect(page.getByDisplayValue('Test University')).toBeVisible();

    // Go back to personal info
    await page.click('text=Previous');
    await expect(page.getByText('Personal Info')).toBeVisible();
    await expect(page.getByDisplayValue('Test User')).toBeVisible();
    await expect(page.getByDisplayValue('test@example.com')).toBeVisible();
  });

  test('preserves data when navigating between steps', async ({ page }) => {
    await page.goto('/profile/setup');

    // Fill personal info
    await page.fill('input[name="fullName"]', 'Data Preservation Test');
    await page.fill('input[name="summary"]', 'This data should be preserved');
    await page.click('text=Continue to Education');

    // Add education
    await page.click('text=Add Education');
    await page.fill('input[placeholder*="institution"]', 'Preservation University');
    await page.click('text=Continue to Work Experience');

    // Add work experience
    await page.click('text=Add Experience');
    await page.fill('input[placeholder*="company"]', 'Preservation Corp');
    await page.click('text=Continue to Skills');

    // Go back to work experience
    await page.click('text=Previous');
    await expect(page.getByDisplayValue('Preservation Corp')).toBeVisible();

    // Go back to education
    await page.click('text=Previous');
    await expect(page.getByDisplayValue('Preservation University')).toBeVisible();

    // Go back to personal info
    await page.click('text=Previous');
    await expect(page.getByDisplayValue('Data Preservation Test')).toBeVisible();
    await expect(page.getByDisplayValue('This data should be preserved')).toBeVisible();
  });

  test('shows progress indicator correctly', async ({ page }) => {
    await page.goto('/profile/setup');

    // Check initial progress
    const progressBar = page.locator('[style*="width"]').first();
    await expect(progressBar).toHaveCSS('width', /16\.66%|17%/); // 1/6 steps

    // Fill personal info and continue
    await page.fill('input[name="fullName"]', 'Progress Test');
    await page.fill('input[name="email"]', 'progress@example.com');
    await page.click('text=Continue to Education');

    // Check progress updated
    await expect(progressBar).toHaveCSS('width', /33\.33%|33%/); // 2/6 steps

    // Continue through remaining steps
    await page.click('text=Continue to Work Experience');
    await expect(progressBar).toHaveCSS('width', /50%/); // 3/6 steps

    await page.click('text=Continue to Skills');
    await expect(progressBar).toHaveCSS('width', /66\.66%|67%/); // 4/6 steps

    await page.click('text=Continue to Certifications');
    await expect(progressBar).toHaveCSS('width', /83\.33%|83%/); // 5/6 steps

    await page.click('text=Review Profile');
    await expect(progressBar).toHaveCSS('width', /100%/); // 6/6 steps
  });

  test('handles multiple entries in each section', async ({ page }) => {
    await page.goto('/profile/setup');

    // Minimal personal info
    await page.fill('input[name="fullName"]', 'Multi Entry Test');
    await page.fill('input[name="email"]', 'multi@example.com');
    await page.click('text=Continue to Education');

    // Add multiple education entries
    await page.click('text=Add Education');
    await page.fill('input[placeholder*="institution"]', 'First University');
    await page.click('text=Add Education');
    
    // Fill second education entry
    const institutionFields = await page.locator('input[placeholder*="institution"]').all();
    await institutionFields[1].fill('Second University');

    await expect(page.getByText('Education 1')).toBeVisible();
    await expect(page.getByText('Education 2')).toBeVisible();

    await page.click('text=Continue to Work Experience');

    // Add multiple work experiences
    await page.click('text=Add Experience');
    await page.fill('input[placeholder*="company"]', 'First Company');
    await page.click('text=Add Experience');
    
    const companyFields = await page.locator('input[placeholder*="company"]').all();
    await companyFields[1].fill('Second Company');

    await expect(page.getByText('Experience 1')).toBeVisible();
    await expect(page.getByText('Experience 2')).toBeVisible();

    // Continue and verify in review
    await page.click('text=Continue to Skills');
    await page.click('text=Continue to Certifications');
    await page.click('text=Review Profile');

    await expect(page.getByText('First University')).toBeVisible();
    await expect(page.getByText('Second University')).toBeVisible();
    await expect(page.getByText('First Company')).toBeVisible();
    await expect(page.getByText('Second Company')).toBeVisible();
  });

  test('can delete entries from sections', async ({ page }) => {
    await page.goto('/profile/setup');

    // Minimal personal info
    await page.fill('input[name="fullName"]', 'Delete Test');
    await page.fill('input[name="email"]', 'delete@example.com');
    await page.click('text=Continue to Education');

    // Add education entries
    await page.click('text=Add Education');
    await page.fill('input[placeholder*="institution"]', 'University to Keep');
    await page.click('text=Add Education');
    
    const institutionFields = await page.locator('input[placeholder*="institution"]').all();
    await institutionFields[1].fill('University to Delete');

    // Delete the second entry
    const deleteButtons = await page.locator('[data-testid="trash-icon"]').all();
    await deleteButtons[1].click();

    // Should only have first entry left
    await expect(page.getByDisplayValue('University to Keep')).toBeVisible();
    await expect(page.getByDisplayValue('University to Delete')).not.toBeVisible();
    await expect(page.getByText('Education 2')).not.toBeVisible();
  });
});