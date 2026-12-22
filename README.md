# CodeSaathi

A coding assistant for students that explains code and errors in Indian languages. Built for the AI for Bharat Hackathon.

**Status: closed hackathon project.** Last developed in March 2026. No further work is planned.

## What is here

- **Backend:** AWS Lambda functions for code explanation, debugging help, Hinglish queries, code review, interview practice, learning paths, progress tracking and documentation translation, using Amazon Bedrock
- **Infrastructure:** AWS SAM template in `infrastructure/`
- **Frontend:** React and TypeScript
- **Browser extension:** Chrome extension for translating documentation

## State as of December 2026

The application and its tests were not run for this summary.

## Known gaps

- Password reset, profile updates, password changes and resending verification codes are not connected to the backend.
- The learning path page is English only.

## Running it

Needs an AWS account with Bedrock access, and will incur AWS charges. See `docs/COMPLETE_DEPLOYMENT_GUIDE.md`.

## License

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE.md). It excludes Anthropic, PBC, so it is not an OSI-approved open source license.
