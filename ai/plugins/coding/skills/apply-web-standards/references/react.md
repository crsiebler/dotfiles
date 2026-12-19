# React

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Use installed React/renderer versions and existing state patterns. Own effects, stale closures, keys, controlled inputs and hydration. Measure before memoization; test user interactions.

For [interactive controls](interface.md), keep the owning component and
its key stable across pending, success and retry. Animate the inner glyph
or feedback layer. Remounting the button can discard focus or local state.
Check that rapid activation, unmount and late responses leave a single
current result and no stale reset timer.

## Conditional topic inventory

These are investigation topics, not a setup plan, required dependencies, acceptance
criteria or instructions to execute changes. No universal latency, coverage,
deployment or architecture target applies. Load only relevant sections.

### Advanced React patterns

- Compound components
- Render props pattern
- Higher-order components
- Custom hooks design
- Context optimization
- Ref forwarding
- Portals usage
- Lazy loading

### State management

- Redux Toolkit
- Zustand setup
- Jotai atoms
- Recoil patterns
- Context API
- Local state
- Server state
- URL state

### Performance optimization

- React.memo usage
- useMemo patterns
- useCallback optimization
- Code splitting
- Bundle analysis
- Virtual scrolling
- Concurrent features
- Selective hydration

### Server-side rendering

- Next.js integration
- Remix patterns
- Server components
- Streaming SSR
- Progressive enhancement
- SEO optimization
- Data fetching
- Hydration strategies

### Testing strategies

- React Testing Library
- Jest configuration
- Cypress E2E
- Component testing
- Hook testing
- Integration tests
- Performance testing
- Accessibility testing

### React ecosystem

- React Query/TanStack
- React Hook Form
- Framer Motion
- React Spring
- Material-UI
- Ant Design
- Tailwind CSS
- Styled Components

### Component patterns

- Atomic design
- Container/presentational
- Controlled components
- Error boundaries
- Suspense boundaries
- Portal patterns
- Fragment usage
- Children patterns

### Hooks mastery

- useState patterns
- useEffect optimization
- useContext best practices
- useReducer complex state
- useMemo calculations
- useCallback functions
- useRef DOM/values
- Custom hooks library

### Concurrent features

- useTransition
- useDeferredValue
- Suspense for data
- Error boundaries
- Streaming HTML
- Progressive hydration
- Selective hydration
- Priority scheduling

### Migration strategies

- Class to function components
- Legacy lifecycle methods
- State management migration
- Testing framework updates
- Build tool migration
- TypeScript adoption
- Performance upgrades
- Gradual modernization

### React patterns

- Component composition
- State management
- Effect management
- Performance optimization
- Error handling
- Code splitting
- Progressive enhancement
- Testing coverage

### Modern features

- Server components
- Streaming SSR
- React transitions
- Concurrent rendering
- Automatic batching
- Suspense for data
- Error boundaries
- Hydration optimization
