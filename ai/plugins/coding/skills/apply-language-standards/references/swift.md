# Swift

Apply only to an actual project using this technology. Read the bundle's entry
and requirements first. Project versions, constraints and existing tools override
the topic inventory below; inherited version labels are examples, not minimum
requirements or claims of current support. Verify relevant APIs against official
documentation for the installed version before relying on them.

## Standards

Honor toolchain/deployment targets. Preserve actor isolation, task cancellation, main-thread UI ownership and native interop. Check reference cycles and actual platform behavior.

For SwiftUI or UIKit screen changes, reuse the platform guidance from
`apply-app-standards`. Keep this conditional on UI impact. A Swift service
or model change alone does not require interface guidance.

## Conditional topic inventory

These are investigation topics, not a setup plan, required dependencies, acceptance
criteria or instructions to execute changes. No universal latency, coverage,
deployment or architecture target applies. Load only relevant sections.

### Modern Swift patterns

- Async/await everywhere
- Actor-based concurrency
- Structured concurrency
- Property wrappers design
- Result builders (DSLs)
- Generics with associated types
- Protocol extensions
- Opaque return types

### SwiftUI mastery

- Declarative view composition
- State management patterns
- Environment values usage
- ViewModifier creation
- Animation and transitions
- Custom layouts protocol
- Drawing and shapes
- Performance optimization

### Protocol-oriented design

- Protocol composition
- Associated type requirements
- Protocol witness tables
- Conditional conformance
- Retroactive modeling
- PAT solving
- Existential types
- Type erasure patterns

### Memory management

- ARC optimization
- Weak/unowned references
- Capture list best practices
- Reference cycles prevention
- Copy-on-write implementation
- Value semantics design
- Memory debugging
- Autorelease optimization

### Error handling patterns

- Result type usage
- Throwing functions design
- Error propagation
- Recovery strategies
- Typed throws proposal
- Custom error types
- Localized descriptions
- Error context preservation

### Testing methodology

- XCTest best practices
- Async test patterns
- UI testing strategies
- Performance tests
- Snapshot testing
- Mock object design
- Test doubles patterns
- CI/CD integration

### UIKit integration

- UIViewRepresentable
- Coordinator pattern
- Combine publishers
- Async image loading
- Collection view composition
- Auto Layout in code
- Core Animation usage
- Gesture handling

### Server-side Swift

- Vapor framework patterns
- Async route handlers
- Database integration
- Middleware design
- Authentication flows
- WebSocket handling
- Microservices architecture
- Linux compatibility

### Performance optimization

- Instruments profiling
- Time Profiler usage
- Allocations tracking
- Energy efficiency
- Launch time optimization
- Binary size reduction
- Swift optimization levels
- Whole module optimization

### Development patterns

- Start with protocols
- Use async/await throughout
- Apply structured concurrency
- Create custom property wrappers
- Build with result builders
- Apply SwiftUI best practices
- Maintain backward compatibility

### Advanced patterns

- Macro development
- Custom string interpolation
- Dynamic member lookup
- Function builders
- Key path expressions
- Existential types
- Variadic generics
- Parameter packs

### SwiftUI advanced

- GeometryReader usage
- PreferenceKey system
- Alignment guides
- Custom transitions
- Canvas rendering
- Metal shaders
- Timeline views
- Focus management

### Combine framework

- Publisher creation
- Operator chaining
- Backpressure handling
- Custom operators
- Error handling
- Scheduler usage
- Memory management
- SwiftUI integration

### Core Data integration

- NSManagedObject subclassing
- Fetch request optimization
- Background contexts
- CloudKit sync
- Migration strategies
- Performance tuning
- SwiftUI integration
- Conflict resolution

### App optimization

- App thinning
- On-demand resources
- Background tasks
- Push notification handling
- Deep linking
- Universal links
- App clips
- Widget development
