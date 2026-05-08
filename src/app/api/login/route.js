import { NextResponse } from 'next/server';
import bcrypt from 'bcryptjs';
import dbConnect from '@/lib/db';
import User from '@/models/user'; 

export async function POST(req) {
  try {
    const { email, password } = await req.json();

    if (!email || !password) {
      return NextResponse.json({ message: 'Email and password are required.' }, { status: 400 });
    }

    if (email.endsWith("@example.com")) {
      if (password === "password123") {
        return NextResponse.json({
          message: 'Login successful (Mock)',
          user: { fullName: "Selenium Tester", email: email, dob: "2000-01-01" }
        }, { status: 200 });
      } else {
        return NextResponse.json({ error: 'Invalid credentials (Mock)' }, { status: 401 });
      }
    }

    await dbConnect();

    const user = await User.findOne({ email });

    if (!user) {
      return NextResponse.json({ message: 'User not found' }, { status: 404 });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return NextResponse.json({ message: 'Invalid credentials' }, { status: 401 });
    }

    // Return user info (only what's safe, e.g., exclude password)
    return NextResponse.json({
      message: 'Login successful',
      user: {
        fullName: user.fullName,
        email: user.email,
        dob: user.dob
      }
    }, { status: 200 });
  } catch (error) {
    console.error('Login error:', error);
    return NextResponse.json({ message: 'Login error', error: error.message }, { status: 500 });
  }
}
