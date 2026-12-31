# Next.js

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Confirm version, router and deployment target. Apply the [React ownership
guidance](react.md#organize-by-feature) for features, components and state.
Preserve the project's router and root or `src/` convention.

### Route and feature boundaries

- Use routes for URL handling, metadata, data loading and composition. Keep
  route-specific code nearby using router-safe conventions. Move shared
  workflows into features and reusable business rules into pure domain modules.
- With the App Router, prefer Server Components for reads and composition.
  Place client boundaries around interactive controls and browser integrations.
  Keep providers as deep as their consumers and required lifetime allow.
  With the Pages Router, retain its data-loading and layout conventions.
- For [rendered UI](interface.md), keep initial content and geometry
  consistent through hydration. Prefer CSS for responsive layout and motion
  preferences. Reserve the final control footprint in loading fallbacks.
  Check focus and pending feedback across client navigation and retries.
- Keep database access, credentials and privileged operations server-side.
  Separate client and server entry points. Pass only necessary, serializable
  data across the boundary. Validate inputs and authorize each mutation on
  the server, including calls made outside the visible UI.

### State lifetime and recovery

- Apply [runtime validation](react.md#runtime-validation-and-zod) in Server
  Actions, Route Handlers and API routes as applicable. Select expected fields
  from form data, preserve repeated entries and validate on the server even
  when the client uses the same schema. Share only browser-safe rules. Check
  permissions and database constraints separately.
- Preserve working native form actions and progressive enhancement where
  supported. Use [React Hook Form selectively](react.md#choose-form-tooling-independently)
  in interactive client components. Keep one submission path and map server
  errors back to the draft. Verify invalid direct submissions cannot mutate data.
- Keep shareable filters and pagination in route or search parameters. Verify
  reload and back/forward navigation. Keep transient editing state local.
- For drafts spanning routes, choose a common layout or equivalent owner
  that survives the intended navigation. Isolate request-specific stores on
  the server. Never share a mutable user store across requests. Reset scoped
  client stores when user or tenant changes. Check hydration with persisted
  preferences and unavailable browser storage.
- Use the project's supported form and mutation mechanisms. Specify whether
  an action consumes edited values or the saved revision. For example, save
  the current draft when publishing or clearly require saving first. Check
  pending submissions, conflicts, input preservation and retry.
- Distinguish a successful empty read, missing resource, denied access and
  temporary failure while preserving disclosure restrictions. Verify cache
  scope, revalidation and post-mutation UI against the installed version.
  Check a second request under a different identity when data is private.

### Partial prefetching with Cache Components

For an App Router prefetching review or migration, check the installed
Next.js version, deployment target and effective config against the
[option reference](https://nextjs.org/docs/app/api-reference/config/next-config-js/partialPrefetching)
and [adoption guide](https://nextjs.org/docs/app/guides/adopting-partial-prefetching).
Prefer top-level `partialPrefetching: true` only when the installed version
and target support it and `cacheComponents: true` is already enabled.
Otherwise leave the option unset. Enabling Cache Components is a separate
migration. Change configuration only when explicitly authorized.

- Audit links whose effective `prefetch` is `true`, including via wrappers.
  They may prefetch cached URL-specific content but lose uncached content
  previously fetched ahead of navigation. Preserve intentional opt-outs.
- Check which content belongs in the shared route shell and which depends
  on `params`, `searchParams` or the session. Provide Suspense fallbacks
  where content waits for navigation.
- If an existing app must retain legacy behavior during migration, document
  the blocker and use `partialPrefetching: false` temporarily where supported.
  Reassess when upgrading Next.js.
- For authorized checks, verify the production build clears any configuration
  warning. Against that build, exercise links to different URLs sharing a
  route. Check back/forward navigation and URL-dependent form defaults for
  stale data, missing content and unexpected full reloads. Report build and
  browser evidence separately.

## Conditional topic inventory

These are investigation topics, not a setup plan, required dependencies, acceptance
criteria or instructions to execute changes. No universal latency, coverage,
deployment or architecture target applies. Load only relevant sections.

### App Router architecture

- Layout patterns
- Template usage
- Page organization
- Route groups
- Parallel routes
- Intercepting routes
- Loading states
- Error boundaries

### Server Components

- Data fetching
- Component types
- Client boundaries
- Streaming SSR
- Suspense usage
- Cache strategies
- Revalidation
- Performance patterns

### Server Actions

- Form handling
- Data mutations
- Validation patterns
- Error handling
- Optimistic updates
- Security practices
- Rate limiting
- Type safety

### Rendering strategies

- Static generation
- Server rendering
- ISR configuration
- Dynamic rendering
- Edge runtime
- Streaming
- PPR (Partial Prerendering)
- Client components

### Performance optimization

- Image optimization
- Font optimization
- Script loading
- Link prefetching
- Bundle analysis
- Code splitting
- Edge caching
- CDN strategy

### Full-stack features

- Database integration
- API routes
- Middleware patterns
- Authentication
- File uploads
- WebSockets
- Background jobs
- Email handling

### Data fetching

- Fetch patterns
- Cache control
- Revalidation
- Parallel fetching
- Sequential fetching
- Client fetching
- SWR/React Query
- Error handling

### SEO implementation

- Metadata API
- Sitemap generation
- Robots.txt
- Open Graph
- Structured data
- Canonical URLs
- Performance SEO
- International SEO

### Deployment strategies

- Vercel deployment
- Self-hosting
- Docker setup
- Edge deployment
- Multi-region
- Preview deployments
- Environment variables
- Monitoring setup

### Testing approach

- Component testing
- Integration tests
- E2E with Playwright
- API testing
- Performance testing
- Visual regression
- Accessibility tests
- Load testing

### Next.js patterns

- Component architecture
- Data fetching patterns
- Caching strategies
- Performance optimization
- Error handling
- Security implementation
- Testing coverage
- Deployment automation
