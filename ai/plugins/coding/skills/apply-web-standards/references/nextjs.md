# Next.js

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Confirm version, router and deployment target. Separate client/server data and secrets; verify version-specific caching, revalidation, server actions and hydration behavior.

For [rendered UI](interface.md), keep initial content and geometry
consistent through hydration. Prefer CSS for responsive layout and motion
preferences. Reserve the final control footprint in loading fallbacks.
Check focus and pending feedback across client navigation and retries.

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
