# CodeSaathi Frontend

React + TypeScript web application for the CodeSaathi multilingual code learning platform.

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **TanStack Query (React Query)** - Server state management
- **Axios** - HTTP client
- **Monaco Editor** - Code editor component
- **i18next** - Internationalization

## Project Structure

```
src/
├── components/     # Reusable UI components
├── pages/          # Page components
├── contexts/       # React contexts (Auth, Theme, etc.)
├── hooks/          # Custom React hooks
├── services/       # API services
├── types/          # TypeScript type definitions
├── utils/          # Utility functions
├── i18n/           # Internationalization files
├── assets/         # Static assets
└── test/           # Frontend unit tests (Vitest)
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
npm install
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Required variables:
- `VITE_API_GATEWAY_URL` - Backend API Gateway URL
- `VITE_COGNITO_USER_POOL_ID` - AWS Cognito User Pool ID (if using)
- `VITE_COGNITO_CLIENT_ID` - AWS Cognito Client ID (if using)

### Development

```bash
npm run dev
```

Runs the app at http://localhost:5173

### Build

```bash
npm run build
```

Builds the app for production to the `dist` folder.

### Preview Production Build

```bash
npm run preview
```

## Features

| Feature | Status |
|---------|--------|
| **Code Explanation** | ✅ Get code explanations in your native language |
| **Debug Assistant** | ✅ Interactive debugging help with multi-turn conversations |
| **Hinglish Query** | ✅ Ask coding questions in mixed languages |
| **Code Review** | ✅ Code quality review with suggestions |
| **User Authentication** | ✅ Email/password and Google OAuth |
| **User Dashboard** | ✅ View query history and learning progress |
| **Learning Paths** | ✅ Personalized 12-week curriculum |
| **Internationalization** | ✅ Support for 6+ Indian languages |
| **Interview Bot** | ⏳ Backend complete, UI not yet implemented |

## Documentation

For comprehensive documentation, see:
- **[Architecture](../docs/ARCHITECTURE.md)** - System architecture and design
- **[API Reference](../docs/API_REFERENCE.md)** - Complete API documentation
- **[Testing Guide](../docs/TESTING_GUIDE.md)** - Testing philosophy and guide
- **[Developer Guide](../docs/DEVELOPER_GUIDE.md)** - Development guidelines
- **[Contributing](../CONTRIBUTING.md)** - How to contribute

## Available Routes

| Route | Description | Status |
|-------|-------------|--------|
| `/` | Home page | ✅ |
| `/login` | User login | ✅ |
| `/signup` | User registration | ✅ |
| `/explain` | Code explanation interface | ✅ |
| `/debug` | Debug assistant interface | ✅ |
| `/query` | Hinglish query interface | ✅ |
| `/review` | Code review interface | ✅ |
| `/dashboard` | User dashboard | ✅ |
| `/interview` | Interview simulator | ⏳ Not yet implemented |

## Development Guidelines

- Use TypeScript for all new files
- Follow React hooks best practices
- Use React Query for server state
- Keep components small and focused
- Write accessible HTML
- Test components with React Testing Library

For detailed guidelines, see:
- **[Developer Guide](../docs/DEVELOPER_GUIDE.md)** - Complete development guide
- **[Contributing Guidelines](../CONTRIBUTING.md)** - Code style and contribution process
- **[Testing Guide](../docs/TESTING_GUIDE.md)** - How to write and run tests

## Additional Resources

- **[Architecture Documentation](../docs/ARCHITECTURE.md)** - System architecture
- **[API Reference](../docs/API_REFERENCE.md)** - Backend API documentation

## License

Apache License 2.0 — see [LICENSE.md](../LICENSE.md) for details.
