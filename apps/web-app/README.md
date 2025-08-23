# Resume Builder Web App

This is a [T3 Stack](https://create.t3.gg/) project bootstrapped with `create-t3-app`.

## Development Setup

### Application Structure

This application uses Next.js App Router with route groups to organize content:

- **Marketing pages**: `/` (landing page), `/about`, `/pricing` - served at root level
- **Application pages**: `/dashboard`, `/templates`, `/builder`, `/profile` - internally routed to `(app)` route group

### Running the Development Server

```bash
pnpm dev
```

The application will be available at `http://localhost:3000`:
- Marketing: `http://localhost:3000/`
- Dashboard: `http://localhost:3000/dashboard`
- Templates: `http://localhost:3000/templates`
- Builder: `http://localhost:3000/builder`
- Profile: `http://localhost:3000/profile`

### Authentication Flow

1. Users sign in from any page on the site
2. After authentication, they're redirected to `/dashboard`
3. All functionality is available under the same domain

## What's next? How do I make an app with this?

We try to keep this project as simple as possible, so you can start with just the scaffolding we set up for you, and add additional things later when they become necessary.

If you are not familiar with the different technologies used in this project, please refer to the respective docs. If you still are in the wind, please join our [Discord](https://t3.gg/discord) and ask for help.

- [Next.js](https://nextjs.org)
- [NextAuth.js](https://next-auth.js.org)
- [Prisma](https://prisma.io)
- [Drizzle](https://orm.drizzle.team)
- [Tailwind CSS](https://tailwindcss.com)
- [tRPC](https://trpc.io)

## Learn More

To learn more about the [T3 Stack](https://create.t3.gg/), take a look at the following resources:

- [Documentation](https://create.t3.gg/)
- [Learn the T3 Stack](https://create.t3.gg/en/faq#what-learning-resources-are-currently-available) — Check out these awesome tutorials

You can check out the [create-t3-app GitHub repository](https://github.com/t3-oss/create-t3-app) — your feedback and contributions are welcome!

## How do I deploy this?

Follow our deployment guides for [Vercel](https://create.t3.gg/en/deployment/vercel), [Netlify](https://create.t3.gg/en/deployment/netlify) and [Docker](https://create.t3.gg/en/deployment/docker) for more information.
