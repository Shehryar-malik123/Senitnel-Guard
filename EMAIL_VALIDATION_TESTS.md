# Email Validation Test Cases

## Quick Testing Guide

### Login Page Tests

#### Test Case 1: Valid Email Login
- Navigate to `/login`
- Email: `test@example.com`
- Password: (any password for registered user)
- Expected: ✓ Valid email feedback, form submits

#### Test Case 2: Invalid Email Format (Missing Domain)
- Email: `user@domain`
- Expected: ❌ Invalid email feedback, form blocked

#### Test Case 3: Invalid Email Format (Missing @)
- Email: `userdomain.com`
- Expected: ❌ Invalid email feedback, form blocked

#### Test Case 4: Empty Email
- Email: (leave empty)
- Password: password123
- Expected: Alert "Email address is required."

#### Test Case 5: Email with Spaces
- Email: `user @example.com`
- Expected: ❌ Invalid email feedback

#### Test Case 6: Valid Email with Plus Addressing
- Email: `user+tag@example.com`
- Expected: ✓ Valid email feedback

### Registration Page Tests

#### Test Case 7: Valid Registration
- Email: `newuser@example.com`
- Username: newuser
- Password: password123
- Confirm Password: password123
- Expected: Success message and redirect to dashboard

#### Test Case 8: Invalid Email Format
- Email: `invalid.email`
- Username: testuser
- Password: password123
- Confirm Password: password123
- Expected: Alert "Please enter a valid email address (e.g., user@example.com)."

#### Test Case 9: Email Too Long
- Email: (255+ characters)
- Expected: Alert about email length

#### Test Case 10: Password Too Short
- Email: `user@example.com`
- Username: testuser
- Password: pass
- Confirm Password: pass
- Expected: Alert "Password must be at least 6 characters long."

#### Test Case 11: Passwords Don't Match
- Email: `user@example.com`
- Username: testuser
- Password: password123
- Confirm Password: password456
- Expected: Alert "Passwords do not match."

#### Test Case 12: Consecutive Dots in Email
- Email: `user..name@example.com`
- Expected: Alert about consecutive dots

#### Test Case 13: Email Starting with Dot
- Email: `.user@example.com`
- Expected: ❌ Invalid email feedback

### Edge Cases

#### Test Case 14: Minimum Valid Email
- Email: `a@b.co`
- Expected: ✓ Valid email feedback

#### Test Case 15: Long but Valid Email
- Email: `verylongemailaddress12345678901234567890@verylongdomainname.co.uk`
- Expected: ✓ Valid email feedback (if under 254 chars)

#### Test Case 16: Email with Subdomain
- Email: `user@mail.example.com`
- Expected: ✓ Valid email feedback

#### Test Case 17: Email with Numbers
- Email: `user123@domain456.com`
- Expected: ✓ Valid email feedback

#### Test Case 18: Email with Hyphen in Domain
- Email: `user@my-domain.com`
- Expected: ✓ Valid email feedback

### Backend Validation Tests (Using Browser DevTools or cURL)

#### Test API Registration with Invalid Email
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"email":"invalid.email","password":"password123"}'
```
Expected Response: `{"status": "error", "message": "Invalid email format..."}`

#### Test API Registration with Valid Email
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"email":"newuser@example.com","password":"password123"}'
```
Expected Response: `{"status": "success", "message": "Registration successful", "uid": "..."}`

## Real-Time Validation Feedback Behavior

### Login Page Email Input
1. User enters email address
2. Feedback hidden while typing
3. User leaves field (blur event)
4. Feedback displays:
   - ✓ Valid email (green) if format is correct
   - ❌ Invalid email format (red) if format is incorrect
5. User types again - feedback disappears

### Register Page Email Input
- Same behavior as login page
- Also validates during form submission

## Common Issues and Solutions

### Issue: Valid emails showing as invalid
**Check:**
- Email has exactly one @
- Has domain with at least one dot
- No spaces before/after
- TLD is at least 2 alphabetic characters

### Issue: Backend rejecting valid frontend emails
**Check:**
- Backend email validation function is called
- Server logs show validation details
- Ensure database isn't flagging duplicate emails

### Issue: Feedback not showing
**Check:**
- JavaScript console for errors
- Email input has correct ID (`email` for login, `email-input` for register)
- Feedback element exists with correct ID (`email-feedback`)

## Performance Notes

- Frontend validation: Instant (runs on client)
- Backend validation: Usually < 100ms (regex processing)
- Total validation time: < 500ms for API calls

## Compliance

- ✓ RFC 5322 simplified email format validation
- ✓ RFC 5321 email length limits
- ✓ OWASP input validation guidelines
- ✓ User-friendly error messages
- ✓ Server-side validation (not relying on HTML5 validation alone)

---

**Last Updated:** December 2024
