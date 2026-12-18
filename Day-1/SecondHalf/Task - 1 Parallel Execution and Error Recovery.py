
import asyncio
import time


async def company_news_agent(company):
    await asyncio.sleep(3.0)

    return {
        "agent": "Company News Agent",
        "result": f"{company} recently announced business expansion."
    }


async def products_agent(company):
    await asyncio.sleep(3.2)

    return {
        "agent": "Products Agent",
        "result": f"{company} offers software and cloud products."
    }


async def leadership_agent(company, fail=False):
    await asyncio.sleep(2.9)

    if fail:
        raise Exception("Leadership information unavailable")

    return {
        "agent": "Leadership Agent",
        "result": f"{company} leadership team manages company operations."
    }



audit_log = []



async def run_agent(agent_name, agent_function, *args):

    try:
        result = await agent_function(*args)

        audit_log.append({
            "agent": agent_name,
            "status": "success",
            "output": result
        })

        return result

    except Exception as error:

        failure = {
            "agent": agent_name,
            "status": "failed",
            "error": str(error)
        }

        audit_log.append(failure)

        return failure



async def final_llm(results):

    print("\nFinal LLM: Aggregating agent outputs...")

    successful = [
        item for item in results
        if item["status"] == "success"
    ]

    failed = [
        item for item in results
        if item["status"] == "failed"
    ]

    summary = "Company Research Summary:\n"

    for item in successful:
        summary += (
            f"\n{item['agent']}: "
            f"{item['result']['result']}"
        )

    if failed:
        summary += "\n\nMissing information:\n"

        for item in failed:
            summary += (
                f"- {item['agent']}: "
                f"{item['error']}\n"
            )

    summary += (
        f"\nSummary produced with "
        f"{len(successful)}/3 sources."
    )

    return summary


async def parallel_execution(company, fail=False):

    audit_log.clear()

    start = time.perf_counter()

    results = await asyncio.gather(

        run_agent(
            "Company News Agent",
            company_news_agent,
            company
        ),

        run_agent(
            "Products Agent",
            products_agent,
            company
        ),

        run_agent(
            "Leadership Agent",
            leadership_agent,
            company,
            fail
        )

    )

    parallel_time = time.perf_counter() - start

    summary = await final_llm(results)

    print("\n", summary)

    print("\nAudit Log:")
    for entry in audit_log:
        print(entry)

    return parallel_time


async def sequential_execution(company):

    start = time.perf_counter()

    await company_news_agent(company)
    await products_agent(company)
    await leadership_agent(company)

    sequential_time = time.perf_counter() - start

    return sequential_time


async def main():

    company = "Zoho"

    
    sequential_time = await sequential_execution(company)

    parallel_time = await parallel_execution(company)

    print("\nPerformance Comparison:")
    print(f"Sequential: {sequential_time:.1f} s")
    print(f"Parallel: {parallel_time:.1f} s")

    print("\n" + "=" * 50)
    print("TEST 2: FAILED SUB-AGENT")
    print("=" * 50)

    await parallel_execution(company, fail=True)


if __name__ == "__main__":
    asyncio.run(main())
