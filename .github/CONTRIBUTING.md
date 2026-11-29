# Contributing to HiveMind Predictor

First off, thank you for considering contributing to HiveMind Predictor! It's people like you that make HiveMind Predictor such a great tool.

## Where do I go from here?

If you've noticed a bug or have a feature request, make one! It's generally best if you get confirmation of your bug or approval for your feature request this way before starting to code.

## Fork & create a branch

If this is something you think you can fix, then fork HiveMind Predictor and create a branch with a descriptive name.

A good branch name would be (where issue #325 is the ticket you're working on):

```sh
git checkout -b 325-add-d3-chart
```

## Get the test suite running

Make sure you have all the dependencies installed:

```sh
# Copy environment file
cp .env.example .env

# Setup everything
npm run setup:all
```

To run the frontend tests:

```sh
cd frontend
npm test
```

To run the backend tests:

```sh
cd backend
uv run pytest
```

## Implement your fix or feature

At this point, you're ready to make your changes. Feel free to ask for help; everyone is a beginner at first :smile_cat:

## Code Conventions

- **Frontend**: Follow Vite, Vue 3, ESLint, Prettier, and Vitest conventions. Run `npm run lint` and `npm run format`.
- **Backend**: We use standard Python conventions. Keep everything typed when possible.

## Pull Request Process

1. Ensure any install or build dependencies are removed before the end of the layer when doing a build.
2. Update the README.md with details of changes to the interface, this includes new environment variables, exposed ports, useful file locations and container parameters.
3. Increase the version numbers in any examples files and the README.md to the new version that this Pull Request would represent.
4. You may merge the Pull Request in once you have the sign-off of two other developers, or if you do not have permission to do that, you may request the second reviewer to merge it for you.
